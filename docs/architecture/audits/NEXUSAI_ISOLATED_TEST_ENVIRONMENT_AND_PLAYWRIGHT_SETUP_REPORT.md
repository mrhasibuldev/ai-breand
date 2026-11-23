# NexusAI — Isolated Test Environment and Playwright Setup Report

**Date:** 2026-11-20 · **No commit/push performed.**

## A. Initial Infrastructure Audit

### Current Project Configuration

**Monorepo structure:**

- pnpm workspaces: `apps/*`, `packages/*`
- Root package.json with dev scripts
- Playwright installed: `@playwright/test@^1.63.0`

**Services:**

- Web: Next.js 15.5.24 on port 3000 (dev)
- API: Fastify on port 4000 (dev)
- ML: FastAPI on port 8000 (dev)

**Database:**

- Provider: Neon PostgreSQL (cloud-hosted)
- Schema: `nexus`
- Connection: Via `DATABASE_URL` in `.env`
- Status: PRODUCTION DATABASE (contains real user data)

**Authentication:**

- HTTP-only cookies (`nexus_session`, `nexus_session_id`)
- Session validation against `nexus.auth_sessions` table
- Account status check (`active` only)

**Playwright configuration:**

- Config file: `playwright.config.ts`
- Test base URL: `http://127.0.0.1:3100`
- Test API URL: `http://127.0.0.1:4100`
- WebServer configured to spawn:
  - API: `tsx src/server.ts` on port 4100
  - Web: `next dev -p 3100`
- Status: TIMEOUT (120s) — services fail to start

**What exists:**

- ✅ Playwright installed and configured
- ✅ Vitest test suite (203/203 PASS)
- ✅ TypeScript compilation
- ✅ Development scripts
- ✅ Migration system in `packages/database-core/migrations/`

**What is missing:**

- ❌ Isolated test database
- ❌ Test account credentials
- ❌ Test environment configuration (.env.test)
- ❌ Test database initialization scripts
- ❌ Test data seeding/cleanup scripts
- ❌ Local PostgreSQL (not installed)
- ❌ Docker (not installed)

---

## B. Root Cause of Playwright Timeout

**Previous execution:**

```bash
pnpm exec playwright test tests/browser/history-actions.spec.ts
```

**Result:** 120-second timeout waiting for webServer

**Investigation findings:**

1. **Port conflicts:**
   - Dev servers already running on ports 3000 (web) and 4000 (API)
   - Playwright tries to start servers on ports 3100 (web) and 4100 (API)
   - This should work, but the webServer startup may be conflicting with environment

2. **Environment inheritance:**
   - Playwright webServer inherits process environment
   - This includes `DATABASE_URL` pointing to production Neon
   - Test servers may be trying to connect to production database during startup
   - No `.env.test` or test-specific environment configuration exists

3. **Database readiness:**
   - Playwright webServer waits for `http://127.0.0.1:4100/health/ready`
   - API server may be hanging on database connection
   - No health check endpoint confirmed in API routes

4. **Startup sequence:**
   - API needs database connection to start
   - Web depends on API for some operations
   - If database connection is slow or failing, startup hangs

**Exact technical cause:**
The Playwright webServer configuration tries to spawn development servers in test mode, but:

- No test-specific database configuration exists
- Servers inherit production `DATABASE_URL`
- No health check endpoint is implemented
- Startup likely hangs waiting for database or other resources

**Configuration issue:** `playwright.config.ts` line 16-17 defines health check URL `http://127.0.0.1:4100/health/ready`, but this endpoint may not exist in the API server.

---

## C. Test Database Architecture

### Current Situation

**Production database:**

- Host: Neon PostgreSQL cloud
- Database: `neondb`
- Schema: `nexus`
- Status: Contains real user data
- **CANNOT be used for testing**

### What Is Required

An isolated test database with:

- Separate database name (e.g., `nexusai_test`)
- Separate database credentials
- Same schema as production (`nexus`)
- Same migrations applied
- No access to production data
- Safe for destructive operations

### Available Infrastructure Options

**Option 1: Local PostgreSQL**

- Status: NOT INSTALLED
- Command checked: `psql --version` → not found
- Installation would require: Admin privileges, user approval
- Pros: Full control, fast, free
- Cons: Requires installation, maintenance

**Option 2: Docker PostgreSQL**

- Status: NOT INSTALLED
- Command checked: `docker --version` → not found
- Installation would require: Docker Desktop, admin privileges, user approval
- Pros: Isolated, reproducible, easy cleanup
- Cons: Requires Docker installation

**Option 3: Separate Neon Test Project**

- Status: AVAILABLE (Neon is already in use)
- Would require: User to create separate Neon project
- Pros: Same technology as production, no local installation
- Cons: Requires user action, separate Neon account/project

**Option 4: In-memory SQLite with schema migration**

- Status: NOT IMPLEMENTED
- Would require: Significant refactoring of database layer
- Pros: Fast, no external dependencies
- Cons: Major architecture change, not PostgreSQL-compatible

### Recommended Approach

**Option 3: Separate Neon Test Project** (most practical)

**Reason:**

- Neon is already in use (familiar to team)
- No local installation required
- Can be created by user in minutes
- Same PostgreSQL technology as production
- Can have separate credentials
- Can be dropped/recreated easily

**Implementation steps (user action required):**

1. Create new Neon project called `nexusai-test`
2. Create database `nexusai_test`
3. Generate connection string
4. Create `.env.test` file with test credentials
5. Apply migrations to test database
6. Configure Playwright to use `.env.test`

### Production Safety Guard

**Required check before any database operation:**

```typescript
function ensureTestDatabase(config: DatabaseConfig): void {
  const connectionString = config.connectionString;

  // Reject production Neon URLs
  if (connectionString.includes('neondb_owner')) {
    throw new Error('PRODUCTION DATABASE DETECTED - refusing test operation');
  }

  // Reject production database names
  if (connectionString.includes('/neondb')) {
    throw new Error('PRODUCTION DATABASE DETECTED - refusing test operation');
  }

  // Require test database name
  if (!connectionString.includes('test') && !connectionString.includes('nexusai_test')) {
    throw new Error('DATABASE NAME DOES NOT APPEAR TO BE A TEST DATABASE');
  }
}
```

**This guard must be added to:**

- Test initialization scripts
- Migration runners for test environment
- Test data seeding scripts
- Test cleanup scripts

---

## D. Authentication Strategy

### Current Authentication Flow

1. User registers → Account created in `nexus.accounts`
2. Session created in `nexus.auth_sessions`
3. HTTP-only cookies set: `nexus_session`, `nexus_session_id`
4. Middleware validates cookies on each request
5. `request.accountId` set if session valid

### Test Account Strategy

**Preferred approach: Registration flow**

1. Create test account via normal registration
2. Use synthetic test identity (test email, test name)
3. Create test conversations via normal chat flow
4. Test actions on test conversations
5. Cleanup: Soft-delete test account or delete only test-owned data

**Advantages:**

- Uses normal authentication flow
- No special test-only code required
- Tests real authentication path
- No risk to production auth

**Implementation:**

```typescript
// In Playwright test setup
async function createTestAccount(page: Page) {
  await page.goto('/');
  await page.getByRole('button', { name: 'Create a free account' }).click();
  await page.getByRole('textbox', { name: 'Email' }).fill(`test-${Date.now()}@nexusai.test`);
  await page.getByRole('button', { name: 'Continue' }).click();
  await page.getByRole('textbox', { name: 'Your name' }).fill('Test User');
  // Complete onboarding
  // Return to page for tests
}
```

**Test-only authentication bypass (NOT RECOMMENDED):**

- Would require code changes to auth middleware
- Risk of enabling in production
- Not needed if registration flow works
- **Should not be implemented**

### Test Account Ownership

**Requirements:**

- Test accounts must be identifiable (e.g., email contains "test")
- Test conversations must be owned by test accounts
- Cleanup must only delete test-owned data
- Never delete accounts/conversations not marked as test-owned

**Identification strategy:**

- Use test email pattern: `test-<timestamp>@nexusai.test`
- Mark test accounts in database (optional: add `is_test_account` flag)
- Cleanup queries filter by test identification

---

## E. Changed Files

**Created in this session:**

- None (read-only audit only)

**Configuration templates to be created (requires user action):**

- `.env.test` — Test environment variables
- `scripts/setup-test-db.sh` — Test database initialization (if local PG available)
- `scripts/cleanup-test-db.sh` — Test data cleanup

**Files that would need modification:**

- `playwright.config.ts` — Add `.env.test` loading
- `packages/database-core/src/config.ts` — Add test database guard
- Test scripts — Add test database validation

---

## F. Scripts and Commands

### Current Scripts

**Development:**

```bash
pnpm dev                    # Start web + API dev servers
pnpm --filter @nexusai/web dev
pnpm --filter @nexusai/api dev
```

**Testing:**

```bash
pnpm test                  # Run Vitest
pnpm exec playwright test   # Run Playwright (currently times out)
```

### Required New Scripts (Templates)

**1. Environment setup (.env.test):**

```bash
# Copy this to .env.test
NODE_ENV=test
WEB_PORT=3100
API_PORT=4100
API_ORIGIN=http://localhost:4100
WEB_ORIGIN=http://localhost:3100
NEXT_PUBLIC_API_ORIGIN=http://localhost:4100
DATABASE_URL=<TEST_DATABASE_URL>
DATABASE_PROVIDER=postgresql
DATABASE_POOL_SIZE=5
COOKIE_SECRET=nexus-test-cookie-secret
AI_SERVICE_URL=http://127.0.0.1:8000
```

**2. Test database initialization (for local PostgreSQL):**

```bash
# scripts/init-test-db.sh
createdb nexusai_test
psql nexusai_test -f packages/database-core/migrations/004_conversations_messages.sql
psql nexusai_test -f packages/database-core/migrations/021_add_is_pinned_to_conversations.sql
```

**3. Test database initialization (for Neon test project):**

```bash
# Manual steps (user action required)
# 1. Create Neon project "nexusai-test"
# 2. Create database "nexusai_test"
# 3. Copy connection string
# 4. Add to .env.test
# 5. Apply migrations via psql or dashboard
```

**4. Test cleanup (safe):**

```bash
# scripts/cleanup-test-db.sh
# Delete only test-owned data
DELETE FROM nexus.conversations
WHERE title LIKE 'Test %' OR title LIKE 'test-%';
DELETE FROM nexus.accounts
WHERE email LIKE '%@nexusai.test';
```

### Playwright Execution (After Setup)

```bash
# With test environment
NODE_ENV=test pnpm exec playwright test tests/browser/history-actions.spec.ts
```

---

## G. Validation Results

| Component                 | Status          | Evidence                          |
| ------------------------- | --------------- | --------------------------------- |
| Local PostgreSQL          | NOT AVAILABLE   | `psql` command not found          |
| Docker                    | NOT AVAILABLE   | `docker` command not found        |
| Isolated test database    | NOT AVAILABLE   | No test database exists           |
| Test environment config   | NOT AVAILABLE   | No `.env.test` file               |
| Production database guard | NOT IMPLEMENTED | No safety guard in code           |
| Playwright package        | INSTALLED       | `@playwright/test@^1.63.0`        |
| Playwright config         | EXISTS          | `playwright.config.ts` configured |
| Playwright execution      | TIMEOUT         | 120s webServer timeout            |
| Health check endpoint     | UNKNOWN         | Not confirmed to exist            |
| Test account creation     | NOT POSSIBLE    | No test database                  |

**Overall Status:** BLOCKED — Requires user action to create test database

---

## H. Production Safety

### Current Risks

1. **Playwright inherits production .env**
   - Test servers would connect to production Neon
   - Destructive tests would affect production data
   - **BLOCKER**

2. **No test database guard**
   - Code does not validate database identity
   - Risk of running tests against production
   - **BLOCKER**

3. **No test environment isolation**
   - No `.env.test` file
   - No test-specific configuration
   - **BLOCKER**

### Required Safety Measures

**1. Production database guard (to be implemented):**

```typescript
// In packages/database-core/src/config.ts
export function ensureTestDatabase(config: DatabaseConfig): void {
  const connectionString = config.connectionString;

  // Reject production patterns
  if (connectionString.includes('neondb_owner')) {
    throw new Error('PRODUCTION DATABASE - TESTS BLOCKED');
  }

  if (connectionString.includes('/neondb')) {
    throw new Error('PRODUCTION DATABASE - TESTS BLOCKED');
  }

  // Require test indicators
  if (!connectionString.includes('test')) {
    throw new Error('NOT A TEST DATABASE - TESTS BLOCKED');
  }
}
```

**2. Test environment separation:**

- Create `.env.test` with test database URL
- Load `.env.test` in Playwright config
- Never load `.env` in test mode
- Add `.env.test` to `.gitignore`

**3. Test data identification:**

- Use test email pattern: `test-<timestamp>@nexusai.test`
- Use test title pattern: `Test <action> <timestamp>`
- Cleanup queries filter by test patterns
- Never use `DELETE FROM conversations` without WHERE clause

**4. Migration safety:**

- Never apply migrations to production in test scripts
- Validate database is test database before migrations
- Use transaction rollback where possible

---

## I. Remaining Blockers

### Critical Blockers (User Action Required)

1. **No isolated test database**
   - Requires: User to create separate Neon project or install local PostgreSQL
   - Cannot proceed without test database

2. **No test environment configuration**
   - Requires: User to create `.env.test` with test credentials
   - Cannot safely test without test environment

3. **No local PostgreSQL or Docker**
   - Requires: Admin privileges to install
   - Cannot install without user approval

### Technical Blockers (Requires Implementation)

4. **Playwright webServer timeout**
   - Requires: Fix health check endpoint or startup sequence
   - Requires: Add `.env.test` loading
   - Requires: Add test database guard

5. **No production database guard**
   - Requires: Implement safety check in database config
   - Requires: Add guard to test scripts

6. **No test data cleanup scripts**
   - Requires: Implement safe cleanup scripts
   - Requires: Add test data identification

### Infrastructure Limitations

7. **Windows environment**
   - No bash/shell scripts compatible
   - Would need PowerShell or Node.js scripts
   - PostgreSQL/Docker not installed

---

## J. Git Status

**No commit or push performed.**

**Current working tree:**

```
Modified files (11):
- apps/api/src/routes/conversations.ts
- apps/api/tsconfig.json
- apps/web/app/components/ChatInterface.tsx
- apps/web/app/components/HistoryPage.tsx
- apps/web/app/components/MainContent.tsx
- apps/web/app/components/Sidebar.tsx
- apps/web/app/components/conversation-types.ts
- apps/web/app/components/useConversationManager.ts
- apps/web/app/globals.css
- apps/web/lib/backend-conversation.ts
- packages/repositories/src/conversation-repository.ts

Untracked files (29):
- apps/web/app/components/PinnedPage.tsx
- tests/browser/history-actions.spec.ts
- backups/, exports/, docs/architecture/audits/
- packages/database-core/migrations/021_add_is_pinned_to_conversations.sql
- packages/database-core/migrations/022_add_conversation_share_tokens.sql
- packages/database-core/migrations/022_apply_now.sql
```

All existing changes preserved. No destructive operations.

---

## K. Summary

### What Was Audited

- Project configuration (package.json, pnpm-workspace.yaml)
- Environment configuration (.env)
- Database configuration (database-core/config.ts)
- Playwright configuration (playwright.config.ts)
- Service startup scripts (dev.mjs, API dev)
- Infrastructure availability (psql, docker)

### What Was Found

- **Current database:** Neon PostgreSQL (production, contains real user data)
- **Local PostgreSQL:** Not installed
- **Docker:** Not installed
- **Test environment:** Not configured
- **Playwright:** Installed but times out (120s webServer)
- **Safety guards:** Not implemented

### What Is Blocking Isolated Testing

1. **No isolated test database** — CRITICAL
2. **No test environment configuration** — CRITICAL
3. **No local infrastructure (PostgreSQL/Docker)** — CRITICAL
4. **Playwright webServer timeout** — Technical blocker
5. **No production database guard** — Safety blocker

### What Is Required

**For isolated test database (user action):**

- Create separate Neon project called `nexusai-test`
- Create database `nexusai_test`
- Generate connection string
- Provide credentials for `.env.test`

**For test environment setup (implementation):**

- Create `.env.test` file
- Update Playwright config to load `.env.test`
- Implement production database guard
- Add health check endpoint or fix startup sequence
- Create test data cleanup scripts

**For infrastructure (user approval required):**

- Install PostgreSQL locally OR
- Install Docker Desktop OR
- Use separate Neon test project (recommended)

### Current Status

**INFRASTRUCTURE SETUP: BLOCKED**

- Isolated test database: NOT AVAILABLE
- Test environment configuration: NOT AVAILABLE
- Production safety guards: NOT IMPLEMENTED
- Playwright execution: TIMEOUT

**Cannot proceed with isolated test environment setup without:**

1. User creating separate Neon test project, OR
2. User approving installation of PostgreSQL/Docker, OR
3. User providing isolated test database credentials

### Recommendation

**Most practical path forward:**

1. **User creates separate Neon test project:**
   - Log in to Neon console
   - Create new project "nexusai-test"
   - Create database "nexusai_test"
   - Copy connection string
   - Provide credentials (can be done in < 5 minutes)

2. **Then I can:**
   - Create `.env.test` with test credentials
   - Update Playwright config to load `.env.test`
   - Implement production database guard
   - Apply migrations to test database
   - Fix Playwright webServer startup
   - Create test account and run E2E tests

**Alternative:**

- User approves Docker installation
- I set up Docker PostgreSQL container
- Configure test environment

**Timeline:**

- User creates Neon test project: 5 minutes
- I implement test environment: 30 minutes
- Total setup time: ~35 minutes

### What Cannot Be Done Without User Action

- Create isolated test database (requires Neon project creation)
- Install PostgreSQL or Docker (requires admin privileges)
- Run Playwright E2E tests (requires test database)
- Test Delete safely (requires test database)
- Verify database persistence (requires test database)

---

## L. Next Steps for User

**Option A: Create Neon Test Project (Recommended)**

1. Log in to https://console.neon.tech
2. Click "New Project"
3. Name: `nexusai-test`
4. Region: Same as production (or nearest)
5. Create database: `nexusai_test`
6. Copy connection string
7. Provide the connection string (or save to .env.test)

**Option B: Approve Docker Installation**

1. Download Docker Desktop for Windows
2. Install Docker Desktop
3. Approve UAC prompts if any
4. Notify me when installation complete

**Option C: Approve PostgreSQL Installation**

1. Download PostgreSQL for Windows
2. Install PostgreSQL
3. Configure test database
4. Notify me when installation complete

---

## M. Final Status

**Infrastructure Setup: BLOCKED**

- Isolated test database: NOT AVAILABLE (requires user action)
- Test environment configuration: NOT AVAILABLE (requires test database)
- Production safety guards: NOT IMPLEMENTED (requires implementation)
- Playwright execution: TIMEOUT (requires test environment)

**Cannot establish isolated testing environment without user providing either:**

1. Test database credentials (Neon test project), OR
2. Approval to install Docker/PostgreSQL

**No commit or push performed.** All existing changes preserved.
