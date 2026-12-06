"""
Check which database the Python script is connecting to
"""
import psycopg2
import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def check_connection():
    print("=" * 70)
    print("DATABASE CONNECTION CHECK")
    print("=" * 70)
    
    env_path = os.path.join(REPO_ROOT, '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('DATABASE_URL='):
                    db_url = line.strip().split('=', 1)[1]
                    print(f"DATABASE_URL found")
                    print(f"Contains: nexus_app_role" if "nexus_app_role" in db_url else "Does NOT contain nexus_app_role")
                    
                    conn = psycopg2.connect(db_url)
                    cur = conn.cursor()
                    cur.execute("SELECT current_user, current_database()")
                    result = cur.fetchone()
                    print(f"Current user: {result[0]}")
                    print(f"Current database: {result[1]}")
                    conn.close()
                    break
    
    print("\n" + "=" * 70)

if __name__ == "__main__":
    check_connection()
