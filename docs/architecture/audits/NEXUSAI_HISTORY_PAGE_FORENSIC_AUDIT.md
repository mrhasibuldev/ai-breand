# NexusAI — History Page UI/UX & Conversation Restoration Forensic Audit

**Date:** 2026-11-20 · **Mode:** READ-ONLY — zero files modified.

## 1. Executive summary

The History Page is **functionally ~70% implemented but visually broken**. Root cause is not a layout bug — it is **missing CSS**: only `.history-item` and `.load-more-button` have rules; every other class (`history-page`, `history-header`, `history-list`, `history-item-icon/content/title/meta/date/messages`) renders with browser defaults. Compounded by `.content-area`'s centering flex layout, cards collapse narrow and meta text joins (`1h ago0 messages`). Data-wise, message counts always show `0` because the list endpoint doesn't return messages and they're never prefetched. Click-to-open and continue-chat **do work** for authenticated users.

**Severity:** MEDIUM (visual) / LOW-MEDIUM (functional — wrong counts, stale ordering).

## 2. Source file inventory

| Concern                        | File                                                                    |
| ------------------------------ | ----------------------------------------------------------------------- |
| History page component         | `apps/web/app/components/HistoryPage.tsx`                               |
| Conversation state/logic       | `apps/web/app/components/useConversationManager.ts`                     |
| Chat (continuation)            | `apps/web/app/components/ChatInterface.tsx`                             |
| Auth gate                      | `apps/web/app/components/AuthContext.tsx`                               |
| Page mounting                  | `apps/web/app/components/MainContent.tsx` (~L199)                       |
| Styling                        | `apps/web/app/globals.css` (§17 History Page ~L1336)                    |
| Backend list/get/create/delete | `apps/api/src/routes/conversations.ts`                                  |
| Backend persistence            | `ConversationRepository`, `MessageRepository` (`@nexusai/repositories`) |
| API client                     | `apps/web/lib/backend-conversation.ts`                                  |

## 3. UI/UX findings (root causes)

| #   | Symptom                        | Root cause                                                                                                                                                                                         | Location                                                              | Fix direction                                                                                                                                      |
| --- | ------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| U1  | Narrow, off-center cards       | `.content-area` is `align-items:center; justify-content:center` — designed for greeting screen, reused for history                                                                                 | `globals.css:359`                                                     | history needs own full-width top-aligned wrapper (e.g., `.history-page { width:100%; max-width:…; margin:0 auto; text-align:left }`)               |
| U2  | Unstyled header/list/meta      | **No CSS rules exist** for `.history-page/.history-header/.history-list/.history-item-icon/.history-item-content/.history-item-title/.history-item-meta/.history-item-date/.history-item-messages` | `globals.css` §17 (only `.history-item`, `.load-more-button` defined) | add complete §17 rule set                                                                                                                          |
| U3  | `1h ago0 messages` joined      | `.history-item-meta` spans have no gap/margin; meta container unstyled                                                                                                                             | `HistoryPage.tsx:169-174` + missing CSS                               | flex meta row with `gap`, secondary text color                                                                                                     |
| U4  | No visual hierarchy            | title/meta/icon unstyled → all same size/weight                                                                                                                                                    | same                                                                  | typography scale: title 15-16px/600, meta 12-13px muted                                                                                            |
| U5  | New Chat button position       | inside `.history-header` (unstyled → inline flow, unpredictable)                                                                                                                                   | `HistoryPage.tsx:149-155`                                             | styled header row: title left, button right                                                                                                        |
| U6  | Cards not clickable-looking    | `.history-item` has hover bg but no `cursor` on base? (hover sets cursor:pointer — OK) but no focus/keyboard support                                                                               | `HistoryPage.tsx:159-163` — `<div onClick>`                           | add `role="button"`, `tabIndex`, `onKeyDown`, `:focus-visible` style                                                                               |
| U7  | No last-message preview        | data never fetched for list (messages only load on open)                                                                                                                                           | `useConversationManager.ts:36-46` sets `messages: []`                 | backend list could include `message_count`/`last_message` (schema already has tables — query-level, no migration needed) or accept preview absence |
| U8  | Guest mode sees only "Sign in" | by design — guest conv is in-memory `'guest'` only, history page gates on `isAuthenticated`                                                                                                        | `HistoryPage.tsx:93`                                                  | acceptable; optionally show guest session separately                                                                                               |

## 4. Conversation functionality audit

| Capability                     | Status                        | Evidence                                                                                                                                                                           |
| ------------------------------ | ----------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| History list loading           | PASS (auth only)              | `loadConversationsFromBackend` → `GET /conversations`                                                                                                                              |
| Conversation selection         | PASS                          | `handleSelectConversation` → `selectConversation` → `loadMessagesForConversation`                                                                                                  |
| Opening existing conversation  | PASS                          | `getConversation` returns `{conversation, messages}`; mapped to local msgs                                                                                                         |
| Loading previous messages      | PASS                          | `messageRepo.listByConversationId`                                                                                                                                                 |
| Preserving message order       | PASS                          | repo returns ordered list (created_at); mapped 1:1                                                                                                                                 |
| Restoring active conversation  | PASS                          | `LAST_ACTIVE_CONV_KEY` localStorage restore on load                                                                                                                                |
| Continuing same conversation   | PASS                          | `activeConversationId` set → `handleSendMessage` reuses convId                                                                                                                     |
| Preserving previous messages   | PASS                          | messages persist via `addMessage`→`createMessage`                                                                                                                                  |
| New Chat separation            | PARTIAL                       | `handleNewChat` immediately `POST /conversations` titled "New Chat" — creates an **empty backend conversation even if user never sends a message** → orphan/empty convs accumulate |
| Refresh/navigation persistence | PASS                          | active conv id in localStorage; messages re-fetched                                                                                                                                |
| Message count on cards         | **FAIL**                      | `conv.messages` is `[]` until opened → every card shows `0 messages`                                                                                                               |
| Timestamp accuracy             | PARTIAL                       | `updatedAt = ended_at ?? started_at`; message inserts don't update conversation row → sort/date reflect **creation time, not last activity**                                       |
| Error state UI                 | PARTIAL/dead                  | `setError` never called on initial load failure (effect lacks catch → unhandled rejection); error UI only reachable via Retry path                                                 |
| Guest conversations in history | NOT VERIFIED/by-design absent | guest mode is in-memory only                                                                                                                                                       |

## 5. Responsive audit

- **Desktop:** broken layout as described (U1–U5) — content centered in flex container instead of full-width column.
- **Tablet/mobile:** `.content-area` padding reduces to 24px @mobile breakpoint; history inherits same centering issue; mobile nav present via `MobileNavigation`. Card itself is flex — will wrap poorly without meta CSS. **NOT VERIFIED live** (requires auth session — Neon write-path blocked).
- Theme: CSS vars (`--surface`, `--border-color`, `--text-primary`, `--bg-hover`) used → dark/light supported automatically once rules exist.

## 6. Data integrity & safety

- **No schema changes needed.** Message count can come from `COUNT(*)` join in `listByAccountId` or a dedicated field; last-message preview likewise. Alternatively frontend could lazy-fetch — but N requests is wasteful; backend aggregate is correct fix.
- `updated_at` staleness fixable by touching conversation row on message insert (repo-level, no migration).
- No risk to existing conversations; all changes are read-path/UI.

## 7. Recommended implementation plan (proposal only)

**Phase A — Layout/CSS (`globals.css` only):**

- Add `.history-page` (width 100%, max-width ~860px, margin auto, text-align left, flex column gap)
- Override `.content-area` centering for history (modifier class or history-page uses `align-self: stretch`)
- Style `.history-header` (flex space-between), `.history-list` (flex column gap 12px), `.history-item-icon`, `.history-item-content` (flex column), `.history-item-title`, `.history-item-meta` (flex gap 12px, muted 12px), `.history-item-date`, `.history-item-messages`
- Responsive: padding adjustments @768/480px
- Risk: none — additive CSS. Test: visual check desktop+mobile.

**Phase B — Card data (`conversations.ts` + repo + `backend-conversation.ts` + `useConversationManager.ts` + `HistoryPage.tsx`):**

- Extend list endpoint to return `message_count` + `last_message_preview` + true `updated_at` (touch conv on message insert)
- Render preview line + real count + relative time
- Risk: low; additive response fields. Test: vitest API tests + manual.

**Phase C — Interaction (`HistoryPage.tsx`):**

- Keyboard-accessible cards (role/tabIndex/onKeyDown), focus-visible style, aria-label with title+date
- Defer empty-conversation creation: only POST /conversations on first actual message send (or delete-if-empty on nav away) — needs small change in `handleNewChat`/ChatInterface flow
- Risk: medium — touches chat init path; test thoroughly.

**Phase D — States & theme:** loading skeleton, empty state (exists), error state wiring (add catch in effect), dark-mode contrast check.

**Phase E — Regression:** vitest suite, tsc, live browser desktop+mobile with auth if Neon test DB becomes available.

## 8. Final assessment

1. **Cause:** missing CSS rules for ~10 classes + `.content-area` centering + unprefetched message data.
2. **Files to fix:** `globals.css` (§17), `HistoryPage.tsx`, `useConversationManager.ts`, `conversations.ts` (+repo), `backend-conversation.ts` types.
3. **Already works:** selection, message loading/order, continuation, refresh persistence, new-chat separation (with orphan caveat).
4. **Incomplete/missing:** card styling, real message counts, last-activity ordering, preview, keyboard a11y, error-state wiring, empty-conv orphans.
5. ** achievable with current architecture? YES** — purely frontend CSS + additive API fields; no schema migration required.
6. **DB/backend changes necessary?** Optional-but-recommended for counts/preview/updated_at (query-level only); layout fixes need none.
7. **Safest sequence:** A (CSS) → B (data) → C (interaction) → D → E.

**Unverified:** live authenticated render (Neon write-path blocked), mobile visual pass, Bengali text rendering in cards.
