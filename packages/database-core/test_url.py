"""Parse DATABASE_URL without exposing the password."""

import os
import urllib.parse

database_url = os.environ.get("DATABASE_URL", "")
if not database_url:
    raise SystemExit("DATABASE_URL is not set")

try:
    parsed = urllib.parse.urlparse(database_url)

    print("DATABASE_URL Analysis:")
    print(f"  Protocol: {parsed.scheme}")
    print(f"  Username: {parsed.username}")
    print(f"  Hostname: {parsed.hostname}")
    print(f"  Port: {parsed.port}")
    print(f"  Database: {parsed.path.lstrip('/')}")
    print(f"  Password: REDACTED (length: {len(parsed.password or '')})")

    password = parsed.password or ""
    special_chars = ['@', ':', '/', '?', '#', '&', '%']
    has_special = any(char in password for char in special_chars)
    print(f"  Password contains special chars: {has_special}")

    encoded_password = urllib.parse.quote(password, safe='')
    print(f"  Encoded password length: {len(encoded_password)}")

except Exception as e:
    print(f"Error parsing URL: {e}")
