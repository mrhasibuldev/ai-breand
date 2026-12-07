"""DATABASE_URL connectivity diagnostic (Windows-compatible, password never printed)."""

import os
import socket
import ssl
import urllib.parse

database_url = os.environ.get("DATABASE_URL", "")
if not database_url:
    raise SystemExit("DATABASE_URL is not set. Configure it in your environment or .env file.")

parsed = urllib.parse.urlparse(database_url)
hostname = parsed.hostname or ""
port = parsed.port or 5432

print("=" * 60)
print("DATABASE_URL DIAGNOSTIC")
print("=" * 60)

print("\nURL Components:")
print(f"  Protocol: {parsed.scheme}")
print(f"  Username: {parsed.username}")
print(f"  Password: REDACTED (length: {len(parsed.password or '')})")
print(f"  Hostname: {hostname}")
print(f"  Port: {port}")
print(f"  Database: {parsed.path.lstrip('/')}")

print("\n" + "=" * 60)
print("DNS RESOLUTION TEST")
print("=" * 60)

try:
    ip_address = socket.gethostbyname(hostname)
    print("DNS Resolution SUCCESS")
    print(f"  Hostname: {hostname}")
    print(f"  IP Address: {ip_address}")
except socket.gaierror as e:
    print("DNS Resolution FAILED")
    print(f"  Error: {e}")
    raise SystemExit(1)

print("\n" + "=" * 60)
print("TCP CONNECTION TEST")
print("=" * 60)

try:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(5)
        result = sock.connect_ex((hostname, port))
        if result == 0:
            print("TCP Connection SUCCESS")
            print(f"  Host: {hostname}:{port}")
        else:
            print("TCP Connection FAILED")
            print(f"  Error code: {result}")
except Exception as e:
    print("TCP Connection FAILED")
    print(f"  Error: {e}")

print("\n" + "=" * 60)
print("SSL/TLS TEST")
print("=" * 60)

try:
    context = ssl.create_default_context()
    with socket.create_connection((hostname, port), timeout=5) as sock:
        with context.wrap_socket(sock, server_hostname=hostname) as ssock:
            print("SSL/TLS SUCCESS")
            print(f"  SSL Version: {ssock.version()}")
except Exception as e:
    print("SSL/TLS FAILED")
    print(f"  Error: {e}")

print("\n" + "=" * 60)
print("POSTGRESQL CONNECTION TEST")
print("=" * 60)

try:
    import psycopg2

    conn = psycopg2.connect(database_url)
    cursor = conn.cursor()

    print("PostgreSQL Connection SUCCESS")
    print(f"  Connected to: {hostname}:{port}")
    print(f"  Database: {parsed.path.lstrip('/')}")

    cursor.execute("SELECT version();")
    version = cursor.fetchone()
    print(f"  PostgreSQL Version: {version[0][:50]}...")

    cursor.execute(
        """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'nexus'
        ORDER BY table_name
        """
    )
    tables = cursor.fetchall()
    print(f"\n  Nexus Schema Tables ({len(tables)}):")
    for table in tables:
        print(f"    - {table[0]}")

    cursor.close()
    conn.close()

except Exception as e:
    print("PostgreSQL Connection FAILED")
    print(f"  Error: {e}")
    print(f"  Type: {type(e).__name__}")

print("\n" + "=" * 60)
print("DIAGNOSTIC COMPLETE")
print("=" * 60)
