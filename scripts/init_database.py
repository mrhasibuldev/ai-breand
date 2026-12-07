"""
NexusAI Database Initializer
Initializes complete database schema from migrations

Creator: Hasibul Only
"""
import os
import sys
import psycopg2
from dotenv import load_dotenv

def init_database():
    """Initialize complete database schema"""
    load_dotenv()
    db_url = os.getenv('DATABASE_URL')
    
    if not db_url:
        print("✗ DATABASE_URL not found in .env")
        return False
    
    migration_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                  'packages', 'database-core', 'migrations', 'COMPLETE_SCHEMA.sql')
    
    if not os.path.exists(migration_path):
        print(f"✗ Migration file not found: {migration_path}")
        return False
    
    try:
        conn = psycopg2.connect(db_url)
        
        with open(migration_path, 'r') as f:
            sql = f.read()
        
        with conn.cursor() as cur:
            cur.execute(sql)
        conn.commit()
        
        print("✓ Complete database schema initialized")
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        return False

if __name__ == "__main__":
    success = init_database()
    sys.exit(0 if success else 1)
