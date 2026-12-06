"""
Inspect RLS policies on accounts table to understand the registration failure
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

def inspect_rls_policies():
    print("=" * 70)
    print("RLS POLICY INSPECTION")
    print("=" * 70)
    
    conn = get_app_connection()
    try:
        with conn.cursor() as cur:
            # Check RLS status on accounts
            cur.execute("""
                SELECT relname, relrowsecurity, relforcerowsecurity
                FROM pg_class
                WHERE relname = 'accounts'
                AND relnamespace = 'nexus'::regnamespace
            """)
            result = cur.fetchone()
            if result:
                print(f"\naccounts table:")
                print(f"  rowsecurity: {result[1]}")
                print(f"  forcerowsecurity: {result[2]}")
            
            # Get RLS policies
            cur.execute("""
                SELECT policyname, permissive, roles, cmd, qual, with_check
                FROM pg_policies
                WHERE tablename = 'accounts'
                AND schemaname = 'nexus'
            """)
            policies = cur.fetchall()
            print(f"\nRLS Policies on accounts:")
            for policy in policies:
                print(f"\n  Policy: {policy[0]}")
                print(f"    Permissive: {policy[1]}")
                print(f"    Roles: {policy[2]}")
                print(f"    Command: {policy[3]}")
                print(f"    USING: {policy[4]}")
                print(f"    WITH CHECK: {policy[5]}")
            
            # Try to test INSERT without authentication
            print(f"\n\nTesting INSERT without authentication:")
            try:
                cur.execute("""
                    INSERT INTO nexus.accounts (auth_issuer, auth_subject, email_normalized, password_hash)
                    VALUES ('test', 'test_subject', 'test@example.com', 'hash')
                """)
                conn.rollback()
                print("  Result: INSERT succeeded (unexpected)")
            except Exception as e:
                conn.rollback()
                print(f"  Result: INSERT failed as expected")
                print(f"  Error: {e}")
    finally:
        conn.close()
    
    print("\n" + "=" * 70)
    print("INSPECTION COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    inspect_rls_policies()
