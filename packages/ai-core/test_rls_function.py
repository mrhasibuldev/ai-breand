"""
Test RLS Function
Test if nexus.get_authenticated_account_id() returns correct value

Creator: Hasibul Only
"""
import os
import sys
import uuid
import psycopg2
from datetime import datetime, timezone

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def get_db_connection():
    """Get database connection from environment"""
    env_path = os.path.join(REPO_ROOT, '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('DATABASE_URL='):
                    db_url = line.strip().split('=', 1)[1]
                    return psycopg2.connect(db_url)
    raise Exception("DATABASE_URL not found in .env")

def test_function():
    """Test the RLS function"""
    import random
    conn = get_db_connection()
    user_a_id = str(uuid.uuid4())
    user_b_id = str(uuid.uuid4())
    random_suffix = random.randint(10000, 99999)
    
    try:
        # Create test accounts
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO nexus.accounts (id, auth_issuer, auth_subject, email_normalized, status, created_at)
                VALUES (%s, 'test', %s, %s, 'active', %s)
            """, (user_a_id, f"user_a_subject_{user_a_id}", f"user_a_test_{random_suffix}@example.com", datetime.now(timezone.utc)))
            cur.execute("""
                INSERT INTO nexus.accounts (id, auth_issuer, auth_subject, email_normalized, status, created_at)
                VALUES (%s, 'test', %s, %s, 'active', %s)
            """, (user_b_id, f"user_b_subject_{user_b_id}", f"user_b_test_{random_suffix+1}@example.com", datetime.now(timezone.utc)))
            conn.commit()
        
        # Create conversation for User A
        conv_id = str(uuid.uuid4())
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO nexus.conversations (id, account_id, title, started_at)
                VALUES (%s, %s, 'User A Conversation', %s)
            """, (conv_id, user_a_id, datetime.now(timezone.utc)))
            conn.commit()
        
        # Test 1: Without setting session variable
        print("Test 1: Without session variable")
        with conn.cursor() as cur:
            cur.execute("SELECT nexus.get_authenticated_account_id()")
            result = cur.fetchone()
            print(f"  get_authenticated_account_id() returns: {result}")
            
            cur.execute("SELECT id FROM nexus.conversations WHERE id = %s", (conv_id,))
            result = cur.fetchone()
            print(f"  Can read conversation: {result is not None}")
        
        # Test 2: With User A session variable
        print("\nTest 2: With User A session variable")
        with conn.cursor() as cur:
            cur.execute("BEGIN")
            cur.execute("SET LOCAL nexus.authenticated_account_id = %s", (user_a_id,))
            cur.execute("SELECT nexus.get_authenticated_account_id()")
            result = cur.fetchone()
            print(f"  get_authenticated_account_id() returns: {result}")
            
            cur.execute("SELECT id FROM nexus.conversations WHERE id = %s", (conv_id,))
            result = cur.fetchone()
            print(f"  Can read conversation: {result is not None}")
            cur.execute("COMMIT")
        
        # Test 3: With User B session variable
        print("\nTest 3: With User B session variable")
        with conn.cursor() as cur:
            cur.execute("BEGIN")
            cur.execute("SET LOCAL nexus.authenticated_account_id = %s", (user_b_id,))
            cur.execute("SELECT nexus.get_authenticated_account_id()")
            result = cur.fetchone()
            print(f"  get_authenticated_account_id() returns: {result}")
            
            cur.execute("SELECT id FROM nexus.conversations WHERE id = %s", (conv_id,))
            result = cur.fetchone()
            print(f"  Can read conversation: {result is not None}")
            cur.execute("COMMIT")
        
        # Cleanup
        with conn.cursor() as cur:
            cur.execute("DELETE FROM nexus.conversations WHERE id = %s", (conv_id,))
            cur.execute("DELETE FROM nexus.accounts WHERE id IN (%s, %s)", (user_a_id, user_b_id))
            conn.commit()
            
    finally:
        conn.close()

if __name__ == "__main__":
    test_function()
