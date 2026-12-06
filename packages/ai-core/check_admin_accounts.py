"""
Check accounts using admin connection to bypass RLS
"""
import psycopg2
import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def check_with_admin():
    print("=" * 70)
    print("ADMIN CONNECTION CHECK")
    print("=" * 70)
    
    env_path = os.path.join(REPO_ROOT, '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('DATABASE_ADMIN_URL='):
                    db_url = line.strip().split('=', 1)[1]
                    print(f"Using DATABASE_ADMIN_URL")
                    
                    conn = psycopg2.connect(db_url)
                    cur = conn.cursor()
                    cur.execute("SELECT current_user, current_database()")
                    result = cur.fetchone()
                    print(f"Current user: {result[0]}")
                    print(f"Current database: {result[1]}")
                    
                    cur.execute("""
                        SELECT id, email_normalized, status, auth_issuer, created_at
                        FROM nexus.accounts
                        WHERE deleted_at IS NULL
                        ORDER BY created_at DESC
                        LIMIT 10
                    """)
                    results = cur.fetchall()
                    print(f"\nTotal accounts: {len(results)}")
                    for row in results:
                        print(f"  {row[1]} - {row[2]} - {row[3]}")
                    conn.close()
                    break
    
    print("\n" + "=" * 70)

if __name__ == "__main__":
    check_with_admin()
