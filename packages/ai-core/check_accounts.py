"""
Check all accounts in database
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

def check_accounts():
    print("=" * 70)
    print("ACCOUNT CHECK")
    print("=" * 70)
    
    conn = get_app_connection()
    try:
        with conn.cursor() as cur:
            # Check all accounts
            cur.execute("""
                SELECT id, email_normalized, status, auth_issuer, created_at
                FROM nexus.accounts
                WHERE deleted_at IS NULL
                ORDER BY created_at DESC
                LIMIT 10
            """)
            results = cur.fetchall()
            print(f"Total accounts: {len(results)}")
            for row in results:
                print(f"  {row[1]} - {row[2]} - {row[3]}")
    finally:
        conn.close()
    
    print("\n" + "=" * 70)

if __name__ == "__main__":
    check_accounts()
