"""
Run the registration function migration using admin connection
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

def run_migration():
    print("=" * 70)
    print("RUNNING REGISTRATION FUNCTION MIGRATION")
    print("=" * 70)
    
    migration_path = os.path.join(REPO_ROOT, 'packages', 'database-core', 'migrations', '028_registration_function.sql')
    
    with open(migration_path, 'r') as f:
        migration_sql = f.read()
    
    conn = get_admin_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(migration_sql)
            conn.commit()
            print("Migration executed successfully")
            
            # Verify function exists
            cur.execute("""
                SELECT routine_name, security_type
                FROM information_schema.routines
                WHERE routine_schema = 'nexus'
                AND routine_name = 'create_account'
            """)
            result = cur.fetchone()
            if result:
                print(f"Function created: {result[0]}")
                print(f"Security type: {result[1]}")
            
            # Verify grant
            cur.execute("""
                SELECT grantee, privilege_type
                FROM information_schema.role_routine_grants
                WHERE routine_schema = 'nexus'
                AND routine_name = 'create_account'
            """)
            grants = cur.fetchall()
            print("Grants:")
            for grant in grants:
                print(f"  {grant[0]}: {grant[1]}")
    except Exception as e:
        conn.rollback()
        print(f"Migration failed: {e}")
        raise
    finally:
        conn.close()
    
    print("\n" + "=" * 70)
    print("MIGRATION COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    run_migration()
