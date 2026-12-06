"""
NexusAI Database Audit Script
Inspects the actual database state and compares with intended schema

Creator: Hasibul Only
"""
import os
import sys
import psycopg2
from psycopg2.extras import RealDictCursor
import json
from datetime import datetime

# Read database URL from .env
def get_database_url():
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('DATABASE_URL='):
                    return line.strip().split('=', 1)[1]
    raise Exception("DATABASE_URL not found in .env")

def audit_database():
    """Audit the actual database state"""
    print("=" * 70)
    print("NEXUSAI DATABASE AUDIT")
    print("=" * 70)

    db_url = get_database_url()
    print(f"\nDatabase URL: {db_url[:50]}...")

    conn = None
    audit_results = {
        "timestamp": datetime.utcnow().isoformat(),
        "database_engine": "PostgreSQL",
        "tables": {},
        "schema": {},
        "migration_history": {}
    }

    try:
        conn = psycopg2.connect(db_url)
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        # 1. Get database version
        cursor.execute("SELECT version()")
        version = cursor.fetchone()
        audit_results["database_version"] = version["version"]
        print(f"\n[1] Database Version:")
        print(f"  {version['version'][:100]}...")

        # 2. List all schemas
        cursor.execute("SELECT schema_name FROM information_schema.schemata WHERE schema_name NOT IN ('pg_catalog', 'information_schema') ORDER BY schema_name")
        schemas = cursor.fetchall()
        audit_results["schema"]["schemas"] = [s["schema_name"] for s in schemas]
        print(f"\n[2] Schemas:")
        for schema in schemas:
            print(f"  - {schema['schema_name']}")

        # 3. List all tables in nexus schema
        cursor.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'nexus'
            ORDER BY table_name
        """)
        tables = cursor.fetchall()
        audit_results["schema"]["nexus_tables"] = [t["table_name"] for t in tables]
        print(f"\n[3] Tables in nexus schema: {len(tables)}")
        for table in tables:
            print(f"  - {table['table_name']}")

        # 4. Inspect each table's columns
        print(f"\n[4] Table Columns and Constraints:")
        for table in tables:
            table_name = table["table_name"]

            cursor.execute("""
                SELECT column_name, data_type, is_nullable, column_default
                FROM information_schema.columns
                WHERE table_schema = 'nexus' AND table_name = %s
                ORDER BY ordinal_position
            """, (table_name,))
            columns = cursor.fetchall()

            cursor.execute("""
                SELECT
                    tc.constraint_name,
                    tc.constraint_type,
                    kcu.column_name,
                    ccu.table_name AS foreign_table_name,
                    ccu.column_name AS foreign_column_name
                FROM information_schema.table_constraints tc
                LEFT JOIN information_schema.key_column_usage kcu
                    ON tc.constraint_name = kcu.constraint_name
                    AND tc.table_schema = kcu.table_schema
                LEFT JOIN information_schema.constraint_column_usage ccu
                    ON tc.constraint_name = ccu.constraint_name
                    AND tc.table_schema = ccu.constraint_schema
                WHERE tc.table_schema = 'nexus' AND tc.table_name = %s
                ORDER BY tc.constraint_type, tc.constraint_name
            """, (table_name,))
            constraints = cursor.fetchall()

            audit_results["tables"][table_name] = {
                "columns": [dict(c) for c in columns],
                "constraints": [dict(c) for c in constraints],
                "column_count": len(columns),
                "constraint_count": len(constraints)
            }

            print(f"\n  {table_name}:")
            print(f"    Columns ({len(columns)}):")
            for col in columns:
                nullable = "NULL" if col["is_nullable"] == "YES" else "NOT NULL"
                default = f" DEFAULT {col['column_default']}" if col["column_default"] else ""
                print(f"      - {col['column_name']}: {col['data_type']} {nullable}{default}")

            if constraints:
                print(f"    Constraints ({len(constraints)}):")
                for cons in constraints:
                    cons_type = cons["constraint_type"]
                    cons_name = cons["constraint_name"]
                    if cons_type == "FOREIGN KEY":
                        print(f"      - {cons_type} {cons_name}: {cons['column_name']} -> {cons['foreign_table_name']}.{cons['foreign_column_name']}")
                    else:
                        print(f"      - {cons_type} {cons_name}")

        # 5. Check for migration tracking table
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_schema = 'nexus' AND table_name = 'schema_migrations'
            )
        """)
        has_migration_table = cursor.fetchone()["exists"]
        audit_results["migration_history"]["has_migration_table"] = has_migration_table

        if has_migration_table:
            cursor.execute("SELECT * FROM nexus.schema_migrations ORDER BY applied_at")
            migrations = cursor.fetchall()
            audit_results["migration_history"]["migrations"] = [dict(m) for m in migrations]
            print(f"\n[5] Migration History: {len(migrations)} migrations")
            for mig in migrations:
                # Handle different column names
                mig_id = mig.get('id', mig.get('version', 'unknown'))
                print(f"  - {mig_id} at {mig['applied_at']}")
        else:
            print(f"\n[5] Migration History: No migration table found")

        # 6. Check row counts
        print(f"\n[6] Row Counts:")
        for table in tables:
            table_name = table["table_name"]
            cursor.execute(f"SELECT COUNT(*) as count FROM nexus.{table_name}")
            count = cursor.fetchone()
            audit_results["tables"][table_name]["row_count"] = count["count"]
            print(f"  - {table_name}: {count['count']} rows")

        # 7. Check indexes
        print(f"\n[7] Indexes:")
        for table in tables:
            table_name = table["table_name"]
            cursor.execute("""
                SELECT indexname, indexdef
                FROM pg_indexes
                WHERE schemaname = 'nexus' AND tablename = %s
                ORDER BY indexname
            """, (table_name,))
            indexes = cursor.fetchall()
            audit_results["tables"][table_name]["indexes"] = [i["indexname"] for i in indexes]
            if indexes:
                print(f"  - {table_name}: {len(indexes)} indexes")
                for idx in indexes:
                    print(f"      - {idx['indexname']}")

        # Save audit results
        audit_path = os.path.join(os.path.dirname(__file__), "DATABASE_AUDIT_RESULTS.json")
        with open(audit_path, 'w', encoding='utf-8') as f:
            json.dump(audit_results, f, indent=2, default=str)

        print(f"\n[8] Audit saved to: {audit_path}")

        print("\n" + "=" * 70)
        print("DATABASE AUDIT COMPLETE")
        print("=" * 70)

        return audit_results

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        return None
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    audit_database()
