"""
Verify API key was stored in database
"""
import psycopg2
import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def get_admin_connection():
    env_path = os.path.join(REPO_ROOT, '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('DATABASE_ADMIN_URL='):
                    db_url = line.strip().split('=', 1)[1]
                    return psycopg2.connect(db_url)
    raise Exception("DATABASE_ADMIN_URL not found")

def verify_api_key():
    print("=" * 70)
    print("API KEY VERIFICATION")
    print("=" * 70)
    
    conn = get_admin_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, key_prefix, name, status, created_at
                FROM nexus.api_keys
                ORDER BY created_at DESC
                LIMIT 5
            """)
            results = cur.fetchall()
            print(f"Total API keys: {len(results)}")
            for row in results:
                print(f"  {row[2]} - {row[3]} - {row[1]}")
    finally:
        conn.close()
    
    print("\n" + "=" * 70)

if __name__ == "__main__":
    verify_api_key()
