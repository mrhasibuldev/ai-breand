"""Run migrations using DATABASE_URL from the environment."""

import os
import subprocess

database_url = os.environ.get("DATABASE_URL")
if not database_url:
    raise SystemExit("DATABASE_URL is not set")

print("Running migrations with the configured DATABASE_URL")

here = os.path.dirname(os.path.abspath(__file__))
result = subprocess.run(["node", "run-migrations.js"], cwd=here, capture_output=True, text=True)

print(result.stdout)
print(result.stderr)
