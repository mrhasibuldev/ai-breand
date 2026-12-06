"""
Debug Nonce Store
Check if the nonce table exists and works

Creator: Hasibul Only
"""
import os
import sys
import psycopg2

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

def check_nonce_table():
    """Check if the nonce table exists"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'nexus' 
                    AND table_name = 'request_nonces'
                )
            """)
            exists = cur.fetchone()[0]
            print(f"Table nexus.request_nonces exists: {exists}")
            
            if exists:
                cur.execute("SELECT COUNT(*) FROM nexus.request_nonces")
                count = cur.fetchone()[0]
                print(f"Current nonce count: {count}")
                
                # Try to insert a test nonce
                cur.execute("""
                    INSERT INTO nexus.request_nonces (nonce, expires_at)
                    VALUES ('test-debug-nonce', clock_timestamp() + interval '5 minutes')
                """)
                conn.commit()
                print("Test nonce inserted successfully")
                
                # Try to insert again (should fail)
                try:
                    cur.execute("""
                        INSERT INTO nexus.request_nonces (nonce, expires_at)
                        VALUES ('test-debug-nonce', clock_timestamp() + interval '5 minutes')
                    """)
                    conn.commit()
                    print("ERROR: Duplicate nonce was allowed!")
                except psycopg2.errors.UniqueViolation:
                    conn.rollback()
                    print("Duplicate nonce correctly rejected")
                
                # Cleanup
                cur.execute("DELETE FROM nexus.request_nonces WHERE nonce = 'test-debug-nonce'")
                conn.commit()
                
    finally:
        conn.close()

if __name__ == "__main__":
    check_nonce_table()
