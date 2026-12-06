"""
Neon Custom Application Role Setup
Creates a dedicated least-privilege role for application runtime without BYPASSRLS

Creator: Hasibul Only
"""
import os
import sys
import psycopg2
import secrets
import string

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

def generate_secure_password():
    """Generate a secure random password"""
    alphabet = string.ascii_letters + string.digits + string.punctuation
    password = ''.join(secrets.choice(alphabet) for _ in range(32))
    return password

def setup_application_role():
    """Create dedicated application role without BYPASSRLS"""
    conn = get_db_connection()
    
    # Role name and password
    role_name = 'nexus_app_role'
    role_password = generate_secure_password()
    
    try:
        with conn.cursor() as cur:
            print("=" * 70)
            print("NEON CUSTOM APPLICATION ROLE SETUP")
            print("=" * 70)
            
            # Check if role already exists
            cur.execute("""
                SELECT rolname, rolsuper, rolbypassrls 
                FROM pg_roles 
                WHERE rolname = %s
            """, (role_name,))
            existing = cur.fetchone()
            
            if existing:
                print(f"\nRole '{role_name}' already exists:")
                print(f"  Superuser: {existing[1]}")
                print(f"  BYPASSRLS: {existing[2]}")
                
                # Drop existing role to recreate
                print(f"\nDropping existing role '{role_name}'...")
                cur.execute(f"DROP ROLE IF EXISTS {role_name}")
                conn.commit()
            
            # Create new role without BYPASSRLS
            print(f"\nCreating new role '{role_name}' without BYPASSRLS...")
            cur.execute(f"""
                CREATE ROLE {role_name} 
                WITH LOGIN 
                NOBYPASSRLS 
                NOSUPERUSER 
                NOCREATEDB 
                NOCREATEROLE 
                NOINHERIT 
                NOREPLICATION 
                PASSWORD %s
            """, (role_password,))
            conn.commit()
            
            print(f"[OK] Role '{role_name}' created")
            print(f"[OK] LOGIN enabled")
            print(f"[OK] NOBYPASSRLS")
            print(f"[OK] NOSUPERUSER")
            print(f"[OK] NOCREATEDB")
            print(f"[OK] NOCREATEROLE")
            
            # Verify role attributes
            cur.execute("""
                SELECT rolname, rolsuper, rolbypassrls, rolcreatedb, rolcreaterole
                FROM pg_roles 
                WHERE rolname = %s
            """, (role_name,))
            result = cur.fetchone()
            print(f"\nVerified role attributes:")
            print(f"  Role: {result[0]}")
            print(f"  Superuser: {result[1]}")
            print(f"  BYPASSRLS: {result[2]}")
            print(f"  Can create DB: {result[3]}")
            print(f"  Can create role: {result[4]}")
            
            # Grant database CONNECT
            print(f"\nGranting database CONNECT privilege...")
            cur.execute("SELECT current_database()")
            db_name = cur.fetchone()[0]
            cur.execute(f"GRANT CONNECT ON DATABASE {db_name} TO {role_name}")
            conn.commit()
            print(f"[OK] CONNECT granted")

            # Grant schema USAGE
            print(f"\nGranting schema USAGE on nexus...")
            cur.execute(f"GRANT USAGE ON SCHEMA nexus TO {role_name}")
            conn.commit()
            print(f"[OK] USAGE on nexus schema granted")

            # Grant table privileges
            print(f"\nGranting table privileges on nexus schema...")
            cur.execute(f"""
                GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA nexus TO {role_name}
            """)
            conn.commit()
            print(f"[OK] SELECT, INSERT, UPDATE, DELETE on all nexus tables")

            # Grant sequence privileges
            print(f"\nGranting sequence privileges...")
            cur.execute(f"""
                GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA nexus TO {role_name}
            """)
            conn.commit()
            print(f"[OK] USAGE, SELECT on all nexus sequences")

            # Grant function EXECUTE
            print(f"\nGranting function EXECUTE privileges...")
            cur.execute(f"""
                GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA nexus TO {role_name}
            """)
            conn.commit()
            print(f"[OK] EXECUTE on all nexus functions")

            # Set default privileges for future tables
            print(f"\nSetting default privileges for future tables...")
            cur.execute(f"""
                ALTER DEFAULT PRIVILEGES IN SCHEMA nexus
                GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO {role_name}
            """)
            cur.execute(f"""
                ALTER DEFAULT PRIVILEGES IN SCHEMA nexus
                GRANT USAGE, SELECT ON SEQUENCES TO {role_name}
            """)
            cur.execute(f"""
                ALTER DEFAULT PRIVILEGES IN SCHEMA nexus
                GRANT EXECUTE ON FUNCTIONS TO {role_name}
            """)
            conn.commit()
            print(f"[OK] Default privileges set")
            
            # Verify table ownership (should remain with neondb_owner)
            print(f"\nVerifying table ownership remains with neondb_owner...")
            cur.execute("""
                SELECT tablename, tableowner 
                FROM pg_tables 
                WHERE schemaname = 'nexus' 
                AND tablename IN ('conversations', 'messages', 'memory_records')
                LIMIT 5
            """)
            for row in cur.fetchall():
                print(f"  {row[0]}: owner={row[1]}")
            
            print(f"\n{'=' * 70}")
            print(f"ROLE SETUP COMPLETE")
            print(f"{'=' * 70}")
            print(f"\nRole Name: {role_name}")
            print(f"Password: {role_password}")
            print(f"\nAdd to .env:")
            print(f"DB_APP_ROLE={role_name}")
            print(f"DB_APP_PASSWORD={role_password}")
            print(f"\nUpdate DATABASE_URL to use the new role:")
            print(f"postgresql://{role_name}:{role_password}@host/database?sslmode=require")
            
            return role_name, role_password
            
    except Exception as e:
        print(f"\nERROR: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    setup_application_role()
