"""
PostgreSQL RLS Root Cause Investigation
Investigates why RLS is not enforcing in the Neon environment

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

def investigate_rls():
    """Investigate RLS configuration and root cause"""
    conn = get_db_connection()
    
    try:
        with conn.cursor() as cur:
            print("=" * 70)
            print("POSTGRESQL RLS ROOT CAUSE INVESTIGATION")
            print("=" * 70)
            
            # 1. Current user and role
            print("\n1. Current Database Role:")
            cur.execute("SELECT current_user, session_user, current_database(), current_schema()")
            result = cur.fetchone()
            print(f"  current_user: {result[0]}")
            print(f"  session_user: {result[1]}")
            print(f"  current_database: {result[2]}")
            print(f"  current_schema: {result[3]}")
            
            # 2. Role privileges
            print("\n2. Role Privileges:")
            cur.execute("""
                SELECT rolname, rolsuper, rolbypassrls, rolcreaterole, rolcreatedb
                FROM pg_roles 
                WHERE rolname = current_user
            """)
            result = cur.fetchone()
            if result:
                print(f"  Role: {result[0]}")
                print(f"  Superuser: {result[1]}")
                print(f"  BYPASSRLS: {result[2]}")
                print(f"  Can create role: {result[3]}")
                print(f"  Can create DB: {result[4]}")
            else:
                print("  No role information found")
            
            # 3. Table ownership
            print("\n3. Table Ownership in nexus schema:")
            cur.execute("""
                SELECT tablename, tableowner, tablespace 
                FROM pg_tables 
                WHERE schemaname = 'nexus'
                ORDER BY tablename
            """)
            for row in cur.fetchall():
                print(f"  {row[0]}: owner={row[1]}, tablespace={row[2]}")
            
            # 4. RLS enabled status
            print("\n4. RLS Enabled Status:")
            cur.execute("""
                SELECT relname, relrowsecurity, relforcerowsecurity 
                FROM pg_class 
                WHERE relname IN ('conversations', 'messages', 'memory_records', 'api_keys')
                AND relnamespace = 'nexus'::regnamespace
            """)
            for row in cur.fetchall():
                print(f"  {row[0]}: rowsecurity={row[1]}, forcerowsecurity={row[2]}")
            
            # 5. RLS policies
            print("\n5. RLS Policies:")
            cur.execute("""
                SELECT schemaname, tablename, policyname, permissive, roles, cmd
                FROM pg_policies 
                WHERE schemaname = 'nexus'
                ORDER BY tablename, policyname
            """)
            for row in cur.fetchall():
                print(f"  Table: {row[1]}")
                print(f"  Policy: {row[2]}")
                print(f"  Permissive: {row[3]}")
                print(f"  Roles: {row[4]}")
                print(f"  Command: {row[5]}")
            
            # 6. Custom auth functions
            print("\n6. Custom Auth Functions:")
            cur.execute("""
                SELECT routine_name, routine_type
                FROM information_schema.routines 
                WHERE routine_schema = 'nexus'
                AND routine_name LIKE '%auth%'
                ORDER BY routine_name
            """)
            for row in cur.fetchall():
                print(f"  {row[0]} ({row[1]})")
            
            # 7. Test the auth function
            print("\n7. Test Auth Function:")
            cur.execute("SELECT nexus.get_authenticated_account_id()")
            result = cur.fetchone()
            print(f"  get_authenticated_account_id(): {result}")
            
            # 8. Check if using SET LOCAL vs SET
            print("\n8. Session Variable Scope Test:")
            cur.execute("BEGIN")
            cur.execute("SET LOCAL nexus.authenticated_account_id = 'test-user-1'")
            cur.execute("SELECT nexus.get_authenticated_account_id()")
            result1 = cur.fetchone()
            print(f"  After SET LOCAL: {result1}")
            cur.execute("COMMIT")
            cur.execute("SELECT nexus.get_authenticated_account_id()")
            result2 = cur.fetchone()
            print(f"  After COMMIT: {result2}")
            
    finally:
        conn.close()

if __name__ == "__main__":
    investigate_rls()
