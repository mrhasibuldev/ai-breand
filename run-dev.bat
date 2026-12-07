@echo off
if not defined DATABASE_URL (
  echo ERROR: DATABASE_URL is not set. Configure it in your environment or .env file.
  exit /b 1
)
cd /d "%~dp0"
pnpm dev
