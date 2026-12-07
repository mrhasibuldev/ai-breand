"""Inspect DATABASE_URL containing special characters (password redacted)."""

import os
import urllib.parse

database_url = os.environ.get("DATABASE_URL", "")
if not database_url:
    raise SystemExit("DATABASE_URL is not set")

parsed = urllib.parse.urlsplit(database_url)
password = parsed.password or ""

print("DATABASE_URL Analysis:")
print(f"  Protocol: {parsed.scheme}")
print(f"  Username: {parsed.username}")
print(f"  Hostname: {parsed.hostname}")
print(f"  Port: {parsed.port}")
print(f"  Database: {parsed.path.lstrip('/')}")
print("  Password: REDACTED")

encoded_password = urllib.parse.quote(password, safe='')
print(f"\nURL-encoded password length: {len(encoded_password)}")
