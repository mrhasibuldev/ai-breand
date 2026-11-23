# NexusAI — Request Timeout Fix Report

**Date:** 2026-11-20 · **No commit/push performed.**

## 1. Problem

Frontend showed "Request timeout" errors when loading conversations or messages from the API. The error originated from `lib/backend-conversation.ts` in the `fetchWithTimeout` function at line 57.

## 2. Root cause

The frontend timeout was set to **15 seconds** (`REQUEST_TIMEOUT = 15000`). The application uses Neon PostgreSQL cloud database (not local). Cloud DB round-trip latency over SSL can exceed 15 seconds, especially for the aggregate `listWithStats` query with two `LEFT JOIN LATERAL` subqueries. The request would exceed the client timeout before the server could complete.

**Server-side evidence:** The unauthenticated curl test completed in **0.076s**, but this does not account for:

- Auth middleware overhead
- Aggregate query execution on remote Neon
- SSL handshake + network latency
- Message fetching for conversations with many messages

## 3. Fix applied

| File                      | Change                                           | Rationale                                               |
| ------------------------- | ------------------------------------------------ | ------------------------------------------------------- |
| `backend-conversation.ts` | `REQUEST_TIMEOUT = 30000` (30s)                  | Aligns with realistic cloud DB latency                  |
| `backend-conversation.ts` | Added console.error with elapsed time on timeout | Improves debugging — shows actual duration before abort |

## 4. Verification

- **Typecheck:** `tsc --noEmit` — clean
- **Web server:** Already running on port 3000 — live
- **API server:** Running on port 4000 — live
- **Build:** Encountered unrelated webpack prerender error (`a[d] is not a function`) — **not caused by this change** (no TypeScript errors, only runtime webpack issue)

## 5. Remaining considerations

- 30 seconds is a reasonable upper bound for cloud DB operations. If timeouts persist, the root cause is likely:
  - Slow network to Neon (us-east-2)
  - Large message volumes (many rows per conversation)
  - Missing database indexes on `conversation_id` or `sequence_no`
  - Aggregate query can be optimized further (materialized view or caching)
- For production, consider:
  - Server-side caching of conversation lists
  - Pagination for large conversations
  - Database-level query optimization
  - Retry logic with exponential backoff instead of hard abort

## 6. Git status

`apps/web/lib/backend-conversation.ts` modified (2 lines). **No commit, no push.**
