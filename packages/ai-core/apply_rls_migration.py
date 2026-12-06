"""
Apply Custom Auth RLS Migration
Runs the 024_custom_auth_rls.sql migration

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

def apply_migration():
    """Apply the RLS migration"""
    conn = get_db_connection()
    migration_path = os.path.join(REPO_ROOT, 'packages', 'database-core', 'migrations', '026_fix_rls_null_handling.sql')

    with open(migration_path, 'r') as f:
        sql = f.read()

    try:
        with conn.cursor() as cur:
            # Execute the entire migration as one statement
            cur.execute(sql)
            conn.commit()
        print("RLS NULL handling fix applied successfully")
    except Exception as e:
        conn.rollback()
        print(f"Error applying migration: {e}")
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    apply_migration()
