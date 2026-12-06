"""
Check RLS Status
Check if RLS is enabled and forced on conversations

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

def check_rls_status():
    """Check RLS status on conversations"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    tablename,
                    rowsecurity
                FROM pg_tables 
                WHERE schemaname = 'nexus' AND tablename = 'conversations'
            """)
            result = cur.fetchone()
            
            if result:
                print(f"Table: nexus.{result[0]}")
                print(f"  RLS Enabled: {result[1]}")
            else:
                print("Table nexus.conversations not found")
                
    finally:
        conn.close()

if __name__ == "__main__":
    check_rls_status()
