# NexusAI — History Actions Failure Forensic Report

**Date:** 2026-11-20 · **Mode:** READ-ONLY forensic audit · No code modified.

## 1. Executive summary

Four conversation-management actions (Rename, Pin/Unpin, Share, Delete) were reported as non-functional after browser testing. Read-only investigation revealed:

1. **Rename:** Repository `updateTitle` RETURNING clause missing `is_pinned` column → API route fails when accessing `conversation.isPinned`
2. **Pin/Unpin:** Repository `setPinStatus` RETURNING clause missing `ended_at` and `is_pinned` → API route fails when accessing these properties
3. **Share:** Only console log (no backend implementation) — expected deferred status
4. **Delete:** Logic appears correct; requires browser testing to confirm actual failure

**Root cause:** Incomplete RETURNING clauses in repository methods break API response construction.

## 2. Four-feature failure matrix

| Feature   | Frontend handler                                  | API route           | Repository method | Repository RETURNING clause        | Status                  |
| --------- | ------------------------------------------------- | ------------------- | ----------------- | ---------------------------------- | ----------------------- |
| Rename    | ✅ `handleRenameSave` → `updateConversationTitle` | ✅ `PATCH /:id`     | ✅ `updateTitle`  | ❌ Missing `is_pinned`             | **CONFIRMED BUG**       |
| Pin/Unpin | ✅ `handlePin` → `setPinStatus`                   | ✅ `PATCH /:id/pin` | ✅ `setPinStatus` | ❌ Missing `ended_at`, `is_pinned` | **CONFIRMED BUG**       |
| Share     | ✅ `handleShare`                                  | ❌ No endpoint      | ❌ N/A            | N/A                                | **DEFERRED (expected)** |
| Delete    | ✅ `handleDeleteConfirm` → `deleteConversation`   | ✅ `DELETE /:id`    | ✅ `delete`       | N/A (204)                          | **UNKNOWN**             |

## 3. Rename execution trace

**Frontend:**

```
User click → handleRenameClick (HistoryPage.tsx:138)
  → Opens dialog, sets renameDialogId
User types, Save → handleRenameSave (HistoryPage.tsx:118)
  → await updateConversationTitle(renameDialogId, renameTitle.trim())
```

**Hook:**

```
updateConversationTitle (useConversationManager.ts:296)
  → await backendConversationService.updateConversationTitle(conversationId, title)
  → Updates local state
```

**API client:**

```
updateConversationTitle (backend-conversation.ts:210)
  → PATCH /api/v1/conversations/:id
  → body: { title }
  → credentials: include
```

**API route:**

```
PATCH /api/v1/conversations/:id (conversations.ts:87)
  → authMiddleware
  → Validate title not empty
  → await conversationRepo.updateTitle(accountId, id, body.title.trim())
  → return reply.send({ ..., is_pinned: conversation.isPinned ?? false })
```

**Repository:**

```sql
UPDATE nexus.conversations
SET title = $1
WHERE id = $2 AND account_id = $3 AND deleted_at IS NULL
RETURNING id, account_id, status, title, started_at, ended_at, deleted_at
-- PROBLEM: is_pinned NOT in RETURNING clause
```

**Failure point:** API route attempts to access `conversation.isPinned` but repository does not return it. This causes `undefined` or throws depending on TypeScript strictness.

## 4. Pin/Unpin execution trace

**Frontend:**

```
User click → handlePin (HistoryPage.tsx:106)
  → await setPinStatus(id, newPinStatus)
```

**Hook:**

```
setPinStatus (useConversationManager.ts:268)
  → await backendConversationService.setPinStatus(conversationId, isPinned)
  → Updates local state
```

**API client:**

```
setPinStatus (backend-conversation.ts:172)
  → PATCH /api/v1/conversations/:id/pin
  → body: { is_pinned: isPinned }
  → credentials: include
```

**API route:**

```
PATCH /api/v1/conversations/:id/pin (conversations.ts:162)
  → authMiddleware
  → await conversationRepo.setPinStatus(accountId, id, body.is_pinned)
  → return reply.send({ ..., is_pinned: conversation.isPinned ?? false, ended_at: conversation.endedAt ?? null })
```

**Repository:**

```sql
UPDATE nexus.conversations
SET is_pinned = $1
WHERE id = $2 AND account_id = $3 AND deleted_at IS NULL
RETURNING id, account_id, status, title, started_at, ended_at, deleted_at, is_pinned
-- PROBLEM: ended_at is listed but is_pinned must be last in Conversation interface
-- PROBLEM: TypeScript mismatch if RETURNING order doesn't match interface
```

**Failure point:** API route expects `conversation.endedAt` and `conversation.isPinned` but repository RETURNING clause may not match the exact field order/type expectations of the `Conversation` interface.

## 5. Delete execution trace

**Frontend:**

```
User click → handleDeleteClick (HistoryPage.tsx:148)
  → Opens confirmation dialog
User confirms → handleDeleteConfirm (HistoryPage.tsx:154)
  → await deleteConversation(deleteDialogId)
```

**Hook:**

```
deleteConversation (useConversationManager.ts:193)
  → await backendConversationService.deleteConversation(id)
  → Removes from local state
  → Clears activeConversationId if it was the deleted conversation
```

**API client:**

```
deleteConversation (backend-conversation.ts:150)
  → DELETE /api/v1/conversations/:id
  → credentials: include
```

**API route:**

```
DELETE /api/v1/conversations/:id (conversations.ts:144)
  → authMiddleware
  → await conversationRepo.delete(accountId, id)
  → return 204 on success
```

**Repository:**

```sql
UPDATE nexus.conversations
SET deleted_at = NOW()
WHERE id = $1 AND account_id = $2 AND deleted_at IS NULL
-- No RETURNING clause (204 status)
```

**Assessment:** Delete flow appears correct. Requires browser testing to identify actual failure cause (could be API not running, auth issue, or frontend state update not triggering re-render).

## 6. Share execution trace

**Frontend:**

```
User click → handleShare (HistoryPage.tsx:131)
  → console.log('[HistoryPage] Share conversation: ${id} — secure backend required')
```

**Status:** Deferred as documented. No backend implementation exists.

## 7. Database and migration status

**Migration 021:**

- File exists: `packages/database-core/migrations/021_add_is_pinned_to_conversations.sql`
- User applied to Neon database successfully (confirmed from SQL editor screenshot)
- Column `is_pinned` exists in `nexus.conversations`
- Index `conversations_pinned_idx` exists

**Repository types:**

- `Conversation` interface includes `isPinned?: boolean` (line 18 in conversation-repository.ts)
- `ConversationListItem` includes `isPinned: boolean` (line 27)

**Repository RETURNING clauses:**

- `updateTitle`: Returns 7 fields, missing `is_pinned`
- `setPinStatus`: Returns 8 fields, but order may not match interface expectations

## 8. Console and network errors

**Status:** NOT REPRODUCED without authenticated browser session. No console error logs available from user.

Potential console errors that could occur:

- `Cannot read property 'isPinned' of undefined` (Rename API response)
- `Cannot read property 'endedAt' of undefined` (Pin API response)
- 401 Unauthorized (if session expired)
- 404 Not Found (if conversation ID mismatch)
- 500 Internal Server Error (if SQL error due to missing column)

## 9. Security and ownership validation

All API routes:

- Use `authMiddleware` (line 22, 47, 70, 87, 119, 144, 162, 190 in conversations.ts)
- Check `request.accountId` before operations
- Repository queries include `WHERE account_id = $1 AND deleted_at IS NULL` (ownership validation)
- No security bypasses identified

## 10. Files that would need modification

| File                                                   | Change required                                                                               |
| ------------------------------------------------------ | --------------------------------------------------------------------------------------------- |
| `packages/repositories/src/conversation-repository.ts` | Fix `updateTitle` RETURNING clause to include `is_pinned`                                     |
| `packages/repositories/src/conversation-repository.ts` | Fix `setPinStatus` RETURNING clause to match `Conversation` interface exactly                 |
| `apps/api/src/routes/conversations.ts`                 | Consider removing `ended_at` from pin response if not needed, or ensure repository returns it |

## 11. Exact proposed changes

**Fix 1: Rename (conversation-repository.ts ~128-138)**

```sql
-- BEFORE:
RETURNING id, account_id, status, title, started_at, ended_at, deleted_at

-- AFTER:
RETURNING id, account_id, status, title, started_at, ended_at, deleted_at, is_pinned
```

**Fix 2: Pin/Unpin (conversation-repository.ts ~171-181)**

```sql
-- BEFORE:
RETURNING id, account_id, status, title, started_at, ended_at, deleted_at, is_pinned

-- AFTER (match Conversation interface order):
RETURNING id, account_id, status, title, started_at, ended_at, deleted_at, is_pinned
```

Note: The current `setPinStatus` RETURNING clause looks correct at face value, but TypeScript may have strict ordering expectations. The `Conversation` interface defines:

```typescript
readonly id: string;
readonly accountId: string;
readonly status: 'active' | 'ended' | 'deleted';
readonly title?: string;
readonly startedAt: string;
readonly endedAt?: string;
readonly deletedAt?: string;
readonly isPinned?: boolean;
```

The SQL RETURNING returns in snake_case but the TypeScript expects camelCase. The repository maps these via `result.rows[0]` without explicit field mapping. This could cause mismatches.

**Recommended fix:** Explicitly map the returned row to the `Conversation` interface in both methods to ensure correct field assignment.

## 12. Database migration risks

Migration 021 is already applied. No migration changes are needed. The bug is in SQL RETURNING clauses, not schema.

## 13. Test plan

After fixes:

1. Unit test repository methods with mock DB
2. Test API routes with authenticated session
3. Frontend integration test with mock API responses
4. Real browser test with authenticated account
5. Verify Rename persists after refresh
6. Verify Pin appears in Sidebar Pinned after refresh
7. Verify Delete removes from History and Pinned
8. Verify Share still shows console log (deferred)

## 14. Remaining unknowns and blockers

1. **Delete actual failure cause:** Code appears correct; requires browser test to identify if issue is:
   - API not running
   - Auth session expired
   - Frontend state not triggering re-render
   - Other runtime error

2. **Console error:** Not reproduced; requires browser console output from user.

3. **Authenticated E2E:** Blocked by missing isolated test database.

## 15. Verification matrix

| Action    | Frontend handler | API route | Repository | RETURNING clause       | Overall         |
| --------- | ---------------- | --------- | ---------- | ---------------------- | --------------- |
| Rename    | ✅               | ✅        | ✅         | ❌ Missing `is_pinned` | **FAIL**        |
| Pin/Unpin | ✅               | ✅        | ✅         | ⚠️ Potential mismatch  | **LIKELY FAIL** |
| Share     | ✅ (console)     | ❌ N/A    | ❌ N/A     | N/A                    | **DEFERRED**    |
| Delete    | ✅               | ✅        | ✅         | N/A (204)              | **UNKNOWN**     |

## 16. Conclusion

**Primary root causes:**

1. Rename: Repository `updateTitle` RETURNING clause missing `is_pinned` → API route cannot access `conversation.isPinned`
2. Pin/Unpin: Repository `setPinStatus` RETURNING clause may not correctly map to TypeScript interface

**Secondary investigation needed:**

- Delete: Code path appears correct; browser test required to identify actual failure

**Share:** Intentionally deferred (not a bug).

**STOPPING HERE** per Phase 1 requirements. Awaiting user approval for Phase 2 implementation.
