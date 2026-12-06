"""
Apply Migration 023 to Database
"""
import os
import sys
import psycopg2

def get_database_url():
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('DATABASE_URL='):
                    return line.strip().split('=', 1)[1]
    raise Exception("DATABASE_URL not found in .env")

def apply_migration():
    db_url = get_database_url()
    migration_path = os.path.join(os.path.dirname(__file__), 'migrations', '023_stage_b_advanced_tables.sql')

    print("Applying Migration 023: Stage B Advanced Tables")
    print(f"Database: {db_url[:50]}...")

    with open(migration_path, 'r') as f:
        migration_sql = f.read()

    conn = None
    try:
        conn = psycopg2.connect(db_url)
        cursor = conn.cursor()

        # Execute migration
        cursor.execute(migration_sql)
        conn.commit()

        print("Migration 023 applied successfully")

        # Verify new tables
        cursor.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'nexus'
            ORDER BY table_name
        """)
        tables = cursor.fetchall()
        print(f"\nTotal tables in nexus schema: {len(tables)}")

        # List new tables from this migration
        new_tables = [
            'model_registry', 'model_capabilities', 'model_versions',
            'skill_registry', 'skill_executions',
            'agent_registry', 'agent_executions', 'agent_tasks',
            'tool_permissions', 'tool_approvals',
            'working_memory', 'episodic_memory', 'semantic_memory',
            'evaluation_benchmarks', 'evaluation_results',
            'feedback_records', 'learning_records',
            'audit_logs', 'inference_provenance',
            'multimodal_assets'
        ]

        print("\nNew tables created:")
        for table in new_tables:
            exists = any(t[0] == table for t in tables)
            status = "OK" if exists else "MISSING"
            print(f"  {status}: {table}")

    except Exception as e:
        print(f"ERROR: {e}")
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    apply_migration()
