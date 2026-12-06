"""
Debug RLS Policies
Check what policies exist on conversations table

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

def check_policies():
    """Check RLS policies on conversations"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    schemaname,
                    tablename,
                    policyname,
                    permissive,
                    roles,
                    cmd,
                    qual,
                    with_check
                FROM pg_policies 
                WHERE schemaname = 'nexus' AND tablename = 'conversations'
                ORDER BY policyname
            """)
            policies = cur.fetchall()
            
            print("RLS Policies on nexus.conversations:")
            print("=" * 80)
            for policy in policies:
                print(f"\nPolicy: {policy[2]}")
                print(f"  Command: {policy[5]}")
                print(f"  Permissive: {policy[3]}")
                print(f"  Roles: {policy[4]}")
                print(f"  USING: {policy[6]}")
                print(f"  WITH CHECK: {policy[7]}")
                
    finally:
        conn.close()

if __name__ == "__main__":
    check_policies()
