"""
Verify registration success in database
"""
import psycopg2
import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def get_app_connection():
    env_path = os.path.join(REPO_ROOT, '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('DATABASE_URL='):
                    db_url = line.strip().split('=', 1)[1]
                    return psycopg2.connect(db_url)
    raise Exception("DATABASE_URL not found")

def verify_registration():
    print("=" * 70)
    print("REGISTRATION VERIFICATION")
    print("=" * 70)
    
    conn = get_app_connection()
    try:
        with conn.cursor() as cur:
            # Check if new user exists
            cur.execute("""
                SELECT id, email_normalized, status, auth_issuer
                FROM nexus.accounts
                WHERE email_normalized = 'newuser2@nexusai.com'
                AND deleted_at IS NULL
            """)
            result = cur.fetchone()
            if result:
                print(f"Account found:")
                print(f"  ID: {result[0]}")
                print(f"  Email: {result[1]}")
                print(f"  Status: {result[2]}")
                print(f"  Auth issuer: {result[3]}")
                print(f"  Password hash stored: {result[4] is not None}")
            else:
                print("Account not found")
            
            # Check sessions
            cur.execute("""
                SELECT id, account_id, expires_at, revoked_at
                FROM nexus.auth_sessions
                WHERE account_id = $1
                ORDER BY created_at DESC
                LIMIT 1
            """, (result[0] if result else '',))
            session = cur.fetchone()
            if session:
                print(f"\nSession found:")
                print(f"  Session ID: {session[0]}")
                print(f"  Account ID: {session[1]}")
                print(f"  Expires: {session[2]}")
                print(f"  Revoked: {session[3]}")
    finally:
        conn.close()
    
    print("\n" + "=" * 70)
    print("VERIFICATION COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    verify_registration()
