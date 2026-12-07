"""Run a migration directly with psycopg2 using DATABASE_URL from the environment."""

import os
import psycopg2

database_url = os.environ.get("DATABASE_URL")
if not database_url:
    raise SystemExit("DATABASE_URL is not set")

here = os.path.dirname(os.path.abspath(__file__))
migration_path = os.path.join(here, "migrations", "013_knowledge_tables.sql")

print("Connecting to database...")

try:
    conn = psycopg2.connect(database_url)
    cursor = conn.cursor()

    print("Connected successfully!")

    with open(migration_path, "r", encoding="utf-8") as f:
        migration_sql = f.read()

    print("Executing migration...")
    cursor.execute(migration_sql)
    conn.commit()
    print("Migration completed successfully!")

    cursor.execute(
        """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'nexus'
        AND table_name IN ('knowledge_sources', 'documents', 'document_chunks', 'document_metadata', 'ingestion_runs', 'knowledge_gaps')
        ORDER BY table_name
        """
    )

    tables = cursor.fetchall()
    print(f"\nCreated tables: {len(tables)}")
    for table in tables:
        print(f"  - {table[0]}")

    cursor.close()
    conn.close()

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
