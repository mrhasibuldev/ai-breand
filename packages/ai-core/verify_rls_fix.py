"""
Verify RLS Fix and Database Configuration
Verifies that nexus_app_role is correctly configured

Creator: Hasibul Only
"""
import os
import sys
import psycopg2
from urllib.parse import quote_plus

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

NEW_ROLE = "nexus_app_role"
NEW_PASSWORD = "o7`!xP5^csA`wq&B@5drx[u*[#G?GJHk"

def get_app_connection():
    """Get application connection using nexus_app_role"""
    env_path = os.path.join(REPO_ROOT, '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('DATABASE_URL='):
                    db_url = line.strip().split('=', 1)[1]
                    return psycopg2.connect(db_url)
    raise Exception("DATABASE_URL not found in .env")

def get_admin_connection():
    """Get admin connection"""
    env_path = os.path.join(REPO_ROOT, '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('DATABASE_ADMIN_URL='):
                    db_url = line.strip().split('=', 1)[1]
                    return psycopg2.connect(db_url)
    raise Exception("DATABASE_ADMIN_URL not found in .env")

def verify_rls_fix():
    """Verify RLS fix is in place"""
    print("=" * 70)
    print("RLS FIX VERIFICATION")
    print("=" * 70)
    
    # Verify application connection uses nexus_app_role
    print("\n1. Application Connection:")
    app_conn = get_app_connection()
    try:
        with app_conn.cursor() as cur:
            cur.execute("SELECT current_user, session_user")
            result = cur.fetchone()
            print(f"  Current user: {result[0]}")
            print(f"  Session user: {result[1]}")
            
            cur.execute("""
                SELECT rolname, rolsuper, rolbypassrls, rolcreatedb, rolcreaterole
                FROM pg_roles 
                WHERE rolname = current_user
            """)
            result = cur.fetchone()
            print(f"  Role: {result[0]}")
            print(f"  Superuser: {result[1]}")
            print(f"  BYPASSRLS: {result[2]}")
            print(f"  Can create DB: {result[3]}")
            print(f"  Can create role: {result[4]}")
            
            if result[0] == NEW_ROLE and result[2] == False:
                print(f"  Status: PASS [OK]")
            else:
                print(f"  Status: FAIL [ERROR]")
    finally:
        app_conn.close()
    
    # Verify admin connection uses neondb_owner
    print("\n2. Admin Connection:")
    admin_conn = get_admin_connection()
    try:
        with admin_conn.cursor() as cur:
            cur.execute("SELECT current_user, session_user")
            result = cur.fetchone()
            print(f"  Current user: {result[0]}")
            print(f"  Session user: {result[1]}")
            
            cur.execute("""
                SELECT rolname, rolsuper, rolbypassrls
                FROM pg_roles 
                WHERE rolname = current_user
            """)
            result = cur.fetchone()
            print(f"  Role: {result[0]}")
            print(f"  Superuser: {result[1]}")
            print(f"  BYPASSRLS: {result[2]}")
            
            if result[0] == 'neondb_owner':
                print(f"  Status: PASS [OK]")
            else:
                print(f"  Status: FAIL [ERROR]")
    finally:
        admin_conn.close()
    
    # Verify RLS enabled on protected tables
    print("\n3. RLS Enabled Status:")
    app_conn = get_app_connection()
    try:
        with app_conn.cursor() as cur:
            cur.execute("""
                SELECT relname, relrowsecurity, relforcerowsecurity 
                FROM pg_class 
                WHERE relname IN ('conversations', 'messages', 'memory_records')
                AND relnamespace = 'nexus'::regnamespace
            """)
            for row in cur.fetchall():
                print(f"  {row[0]}: rowsecurity={row[1]}, forcerowsecurity={row[2]}")
                if row[1] and row[2]:
                    print(f"    Status: PASS [OK]")
                else:
                    print(f"    Status: FAIL [ERROR]")
    finally:
        app_conn.close()
    
    print("\n" + "=" * 70)
    print("VERIFICATION COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    verify_rls_fix()
