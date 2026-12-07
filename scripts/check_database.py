"""
NexusAI Database Connection Checker
Verifies PostgreSQL connection and schema status

Creator: Hasibul Only
"""
import os
import sys
import psycopg2
from dotenv import load_dotenv

def check_database():
    """Check database connection and schema"""
    load_dotenv()
    db_url = os.getenv('DATABASE_URL')
    
    if not db_url:
        print("✗ DATABASE_URL not found in .env")
        return False
    
    try:
        conn = psycopg2.connect(db_url)
        print("✓ Database connection successful")
        
        with conn.cursor() as cur:
            # Check if nexus schema exists
            cur.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.schemas 
                    WHERE schema_name = 'nexus'
                )
            """)
            schema_exists = cur.fetchone()[0]
            print(f"  Schema 'nexus' exists: {schema_exists}")
            
            if schema_exists:
                # Count tables
                cur.execute("""
                    SELECT COUNT(*) 
                    FROM information_schema.tables 
                    WHERE table_schema = 'nexus'
                """)
                table_count = cur.fetchone()[0]
                print(f"  Tables in nexus schema: {table_count}")
                
                # List key tables
                cur.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'nexus'
                    ORDER BY table_name
                """)
                tables = [row[0] for row in cur.fetchall()]
                print(f"  Tables: {', '.join(tables[:10])}")
                if len(tables) > 10:
                    print(f"  ... and {len(tables) - 10} more")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ Database check failed: {e}")
        return False

if __name__ == "__main__":
    success = check_database()
    sys.exit(0 if success else 1)
