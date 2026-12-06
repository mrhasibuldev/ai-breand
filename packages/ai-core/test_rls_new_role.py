"""
Test RLS with the new application role
Verifies that RLS enforcement works with nexus_app_role

Creator: Hasibul Only
"""
import os
import sys
import uuid
import psycopg2
from datetime import datetime, timezone
from urllib.parse import quote_plus

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

NEW_ROLE = "nexus_app_role"
NEW_PASSWORD = "o7`!xP5^csA`wq&B@5drx[u*[#G?GJHk"

def get_db_connection():
    """Get database connection from environment"""
    env_path = os.path.join(REPO_ROOT, '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('DATABASE_URL='):
                    db_url = line.strip().split('=', 1)[1]
                    # Replace role and password with URL-encoded password
                    encoded_password = quote_plus(NEW_PASSWORD, safe='')
                    db_url = db_url.replace('neondb_owner:npg_bTiBPfOK86Jc', f'{NEW_ROLE}:{encoded_password}')
                    return psycopg2.connect(db_url)
    raise Exception("DATABASE_URL not found in .env")

def get_admin_connection():
    """Get admin database connection (using original role)"""
    env_path = os.path.join(REPO_ROOT, '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('DATABASE_URL='):
                    db_url = line.strip().split('=', 1)[1]
                    return psycopg2.connect(db_url)
    raise Exception("DATABASE_URL not found in .env")

def test_rls_with_new_role():
    """Test RLS using the new application role"""
    conn = get_db_connection()
    user_a_id = str(uuid.uuid4())
    user_b_id = str(uuid.uuid4())
    
    try:
        with conn.cursor() as cur:
            print("=" * 70)
            print("RLS TEST WITH NEW APPLICATION ROLE")
            print("=" * 70)
            
            # Verify current role
            cur.execute("SELECT current_user, session_user")
            result = cur.fetchone()
            print(f"\nCurrent role: {result[0]}")
            print(f"Session user: {result[1]}")
            
            # Check BYPASSRLS status
            cur.execute("""
                SELECT rolname, rolsuper, rolbypassrls 
                FROM pg_roles 
                WHERE rolname = current_user
            """)
            result = cur.fetchone()
            print(f"\nRole attributes:")
            print(f"  Superuser: {result[1]}")
            print(f"  BYPASSRLS: {result[2]}")
            
            # Create test accounts using admin connection
            admin_conn = None
            try:
                admin_conn = get_admin_connection()
                with admin_conn.cursor() as admin_cur:
                    admin_cur.execute("""
                        INSERT INTO nexus.accounts (id, auth_issuer, auth_subject, email_normalized, status, created_at)
                        VALUES (%s, 'test', %s, %s, 'active', %s)
                    """, (user_a_id, f"user_a_subject_{user_a_id}", f"user_a@test.com", datetime.now(timezone.utc)))
                    admin_cur.execute("""
                        INSERT INTO nexus.accounts (id, auth_issuer, auth_subject, email_normalized, status, created_at)
                        VALUES (%s, 'test', %s, %s, 'active', %s)
                    """, (user_b_id, f"user_b_subject_{user_b_id}", f"user_b@test.com", datetime.now(timezone.utc)))
                    admin_conn.commit()
            finally:
                if admin_conn:
                    admin_conn.close()
            
            # Create conversation for User A using admin connection
            conv_id = str(uuid.uuid4())
            admin_conn = None
            try:
                admin_conn = get_admin_connection()
                with admin_conn.cursor() as admin_cur:
                    admin_cur.execute("SET LOCAL nexus.authenticated_account_id = %s", (user_a_id,))
                    admin_cur.execute("""
                        INSERT INTO nexus.conversations (id, account_id, title, started_at)
                        VALUES (%s, %s, 'User A Conversation', %s)
                    """, (conv_id, user_a_id, datetime.now(timezone.utc)))
                    admin_conn.commit()
            finally:
                if admin_conn:
                    admin_conn.close()
            
            # Test 1: Without authenticated context (should DENY)
            print("\nTest 1: Without authenticated context")
            cur.execute("SELECT nexus.get_authenticated_account_id()")
            result = cur.fetchone()
            print(f"  Authenticated account: {result}")
            
            cur.execute("SELECT id FROM nexus.conversations WHERE id = %s", (conv_id,))
            result = cur.fetchone()
            print(f"  Can read conversation: {result is not None}")
            print(f"  Expected: False (DENY)")
            print(f"  Result: {'PASS' if result is None else 'FAIL'}")
            
            # Test 2: With User A context (should ALLOW)
            print("\nTest 2: With User A authenticated context")
            cur.execute("BEGIN")
            cur.execute("SET LOCAL nexus.authenticated_account_id = %s", (user_a_id,))
            cur.execute("SELECT nexus.get_authenticated_account_id()")
            result = cur.fetchone()
            print(f"  Authenticated account: {result}")
            
            cur.execute("SELECT id, account_id FROM nexus.conversations WHERE id = %s", (conv_id,))
            result = cur.fetchone()
            print(f"  Can read conversation: {result is not None}")
            if result:
                print(f"  Conversation account_id: {result[1]}")
            print(f"  Expected: True (ALLOW)")
            print(f"  Result: {'PASS' if result is not None else 'FAIL'}")
            cur.execute("COMMIT")
            
            # Test 3: With User B context (should DENY)
            print("\nTest 3: With User B authenticated context")
            cur.execute("BEGIN")
            cur.execute("SET LOCAL nexus.authenticated_account_id = %s", (user_b_id,))
            cur.execute("SELECT nexus.get_authenticated_account_id()")
            result = cur.fetchone()
            print(f"  Authenticated account: {result}")
            
            cur.execute("SELECT id FROM nexus.conversations WHERE id = %s", (conv_id,))
            result = cur.fetchone()
            print(f"  Can read User A's conversation: {result is not None}")
            print(f"  Expected: False (DENY)")
            print(f"  Result: {'PASS' if result is None else 'FAIL'}")
            cur.execute("COMMIT")
            
            # Cleanup
            admin_conn = None
            try:
                admin_conn = get_admin_connection()
                with admin_conn.cursor() as admin_cur:
                    admin_cur.execute("SET LOCAL nexus.authenticated_account_id = %s", (user_a_id,))
                    admin_cur.execute("DELETE FROM nexus.conversations WHERE id = %s", (conv_id,))
                    admin_cur.execute("DELETE FROM nexus.accounts WHERE id IN (%s, %s)", (user_a_id, user_b_id))
                    admin_conn.commit()
            finally:
                if admin_conn:
                    admin_conn.close()
            
            print("\n" + "=" * 70)
            print("RLS TEST COMPLETE")
            print("=" * 70)
            
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    test_rls_with_new_role()
