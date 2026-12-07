"""
NexusAI Migration Applier
Applies pending database migrations

Creator: Hasibul Only
"""
import os
import sys
import psycopg2
from dotenv import load_dotenv

def apply_migrations():
    """Apply pending migrations"""
    load_dotenv()
    db_url = os.getenv('DATABASE_URL')
    
    if not db_url:
        print("✗ DATABASE_URL not found in .env")
        return False
    
    migrations_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                  'packages', 'database-core', 'migrations')
    
    if not os.path.exists(migrations_dir):
        print(f"✗ Migrations directory not found: {migrations_dir}")
        return False
    
    try:
        conn = psycopg2.connect(db_url)
        
        # Get migration files (001-026, skip COMPLETE_SCHEMA and test files)
        migration_files = sorted([
            f for f in os.listdir(migrations_dir) 
            if f.endswith('.sql') and f.startswith(('00', '01', '02')) and f != 'COMPLETE_SCHEMA.sql'
        ])
        
        print(f"Found {len(migration_files)} migration files")
        
        for migration_file in migration_files:
            print(f"Applying {migration_file}...")
            with open(os.path.join(migrations_dir, migration_file), 'r') as f:
                sql = f.read()
            
            with conn.cursor() as cur:
                cur.execute(sql)
            conn.commit()
            print(f"✓ Applied {migration_file}")
        
        print(f"✓ {len(migration_files)} migrations applied successfully")
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ Migration failed: {e}")
        conn.rollback()
        return False

if __name__ == "__main__":
    success = apply_migrations()
    sys.exit(0 if success else 1)
