"""
Enable RLS on Tables
Simply enables RLS on all user-owned tables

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

def enable_rls():
    """Enable RLS on all user-owned tables"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("ALTER TABLE nexus.accounts ENABLE ROW LEVEL SECURITY")
            cur.execute("ALTER TABLE nexus.user_profiles ENABLE ROW LEVEL SECURITY")
            cur.execute("ALTER TABLE nexus.conversations ENABLE ROW LEVEL SECURITY")
            cur.execute("ALTER TABLE nexus.messages ENABLE ROW LEVEL SECURITY")
            cur.execute("ALTER TABLE nexus.memory_records ENABLE ROW LEVEL SECURITY")
            cur.execute("ALTER TABLE nexus.library_items ENABLE ROW LEVEL SECURITY")
            cur.execute("ALTER TABLE nexus.notification_preferences ENABLE ROW LEVEL SECURITY")
            conn.commit()
        print("RLS enabled on all tables successfully")
    except Exception as e:
        conn.rollback()
        print(f"Error enabling RLS: {e}")
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    enable_rls()
