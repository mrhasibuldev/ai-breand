"""
Generate ERD from actual database schema
"""
import os
import sys
import psycopg2
from collections import defaultdict

def get_database_url():
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('DATABASE_URL='):
                    return line.strip().split('=', 1)[1]
    raise Exception("DATABASE_URL not found in .env")

def generate_erd():
    db_url = get_database_url()
    conn = None

    try:
        conn = psycopg2.connect(db_url)
        cursor = conn.cursor()

        # Get all tables in nexus schema
        cursor.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'nexus'
            ORDER BY table_name
        """)
        tables = [t[0] for t in cursor.fetchall()]

        # Get foreign keys
        cursor.execute("""
            SELECT
                tc.table_name,
                kcu.column_name,
                ccu.table_name AS foreign_table_name,
                ccu.column_name AS foreign_column_name
            FROM information_schema.table_constraints tc
            JOIN information_schema.key_column_usage kcu
                ON tc.constraint_name = kcu.constraint_name
                AND tc.table_schema = kcu.table_schema
            JOIN information_schema.constraint_column_usage ccu
                ON tc.constraint_name = ccu.constraint_name
                AND tc.table_schema = ccu.constraint_schema
            WHERE tc.table_schema = 'nexus'
                AND tc.constraint_type = 'FOREIGN KEY'
            ORDER BY tc.table_name, kcu.column_name
        """)
        fks = cursor.fetchall()

        # Build Mermaid ERD
        erd = ["erDiagram"]
        erd.append("  nexus {")

        for table in tables:
            # Get columns
            cursor.execute("""
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_schema = 'nexus' AND table_name = %s
                ORDER BY ordinal_position
            """, (table,))
            columns = cursor.fetchall()

            erd.append(f"    {table} {{")
            for col in columns:
                col_name, data_type, is_nullable = col
                pk = "PK" if col_name == "id" else ""
                nullable = "" if is_nullable == "NO" else "NULL"
                erd.append(f"      {col_name} {data_type} {pk} {nullable}")
            erd.append("    }")

        erd.append("  }")

        # Add relationships
        for fk in fks:
            table, column, foreign_table, foreign_column = fk
            erd.append(f"  {table} ||--o| {foreign_table} : \"{column}\"")

        erd.append("")

        mermaid_content = "\n".join(erd)

        # Save to file
        erd_path = os.path.join(os.path.dirname(__file__), "DATABASE_ERD.mmd")
        with open(erd_path, 'w', encoding='utf-8') as f:
            f.write(mermaid_content)

        print(f"ERD generated: {erd_path}")
        print(f"Total tables: {len(tables)}")
        print(f"Total relationships: {len(fks)}")

        return mermaid_content

    except Exception as e:
        print(f"ERROR: {e}")
        raise
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    generate_erd()
