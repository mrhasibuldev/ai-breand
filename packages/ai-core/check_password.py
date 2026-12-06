"""
Check password hash for the test user
"""
import psycopg2
import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def check_password():
    print("=" * 70)
    print("PASSWORD HASH CHECK")
    print("=" * 70)
    
    env_path = os.path.join(REPO_ROOT, '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('DATABASE_ADMIN_URL='):
                    db_url = line.strip().split('=', 1)[1]
                    
                    conn = psycopg2.connect(db_url)
                    cur = conn.cursor()
                    cur.execute("""
                        SELECT id, email_normalized, password_hash
                        FROM nexus.accounts
                        WHERE email_normalized = 'testuser4@nexusai.com'
                        AND deleted_at IS NULL
                    """)
                    result = cur.fetchone()
                    if result:
                        print(f"Account found:")
                        print(f"  ID: {result[0]}")
                        print(f"  Email: {result[1]}")
                        print(f"  Password hash present: {result[2] is not None}")
                        print(f"  Password hash: {result[2][:20] if result[2] else None}...")
                    else:
                        print("Account not found")
                    conn.close()
                    break
    
    print("\n" + "=" * 70)

if __name__ == "__main__":
    check_password()
