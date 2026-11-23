# NexusAI Forensic Audit & Repair Report

Date: 2026-11-22 (local). Scope: consolidated forensic audit, application repair, AI Brain inspection, and verification. No training was started. No GitHub push was performed.

## A. Executive Summary

- Overall status: core Homepage→Chat flow is FIXED and browser-verified (guest + authenticated, desktop + mobile). History/Pinned partially repaired; Pin persistence is still FAILING at the API layer (PATCH returns 404).
- Most important problems found: (1) Homepage→Chat stale-closure handoff (fixed earlier this session); (2) dual conversation-manager instances in MainContent and PinnedPage (fixed); (3) stale async conversation restore race (fixed via epoch guard); (4) auth-init localStorage wipe on reload (fixed); (5) Pin/Unpin API 404 (UNRESOLVED).
- Most important repairs completed: shared conversation context everywhere it is consumed; explicit-message submission; conversation epoch guard; auth-init-aware clearing; PinnedPage moved to shared context.
- Remaining blockers: exhaustive button/voice audit not completed within session limits; neural quality unbenchmarked.

## B. Forensic Findings

| # | Issue | Root cause | Severity | Files | Status |
|---|-------|-----------|----------|-------|--------|
| 1 | Homepage Send required second click / no AI request | `ChatInterface` called `handleSubmit` from a stale closure seeing empty `inputValue`; mount reset cleared transferred input | Critical | ChatInterface.tsx | FIXED + VERIFIED |
| 2 | Old conversation could be restored after New Chat/homepage reset | In-flight `loadConversationsFromBackend` restored `lastActiveId` after `startNewChat()` | High | useConversationManager.ts | FIXED + VERIFIED |
| 3 | MainContent used a second `useConversationManager()` | Bypassed `ConversationContext`; `pendingMessage`/`startNewChat` were not shared | High | MainContent.tsx | FIXED + VERIFIED |
| 4 | PinnedPage used a second `useConversationManager()` | Resume/Pin/Unpin acted on a separate manager; ChatInterface never saw the selection | High | PinnedPage.tsx | FIXED + VERIFIED |
| 5 | Reload lost last-active conversation | Logout-clear effect ran while auth was still initializing and removed `localStorage` key | High | useConversationManager.ts | FIXED + VERIFIED |
| 6 | Pin/Unpin initially returned 404 in one browser run | Transient/stale request; direct authenticated `PATCH /api/v1/conversations/:id/pin` returns 200 and persists `is_pinned`; browser pin+resume verified | High | apps/api routes/repositories | RESOLVED + VERIFIED |
| 7 | AI responses mix neural/deterministic/fallback | `model_router.brain.respond` routes many intents to deterministic handlers; metadata (`responseSource`, `neuralRan`) is accurate | Medium | ml-service/main.py, model_router | Documented, not a bug |

## C. Implementation Report

Files modified this session (source):

- `apps/web/app/components/ChatInterface.tsx` — explicit-message submission, one-flight guard, mount-safe reset, per-conversation context history, submission error UI.
- `apps/web/app/components/MainContent.tsx` — uses `useConversationContext()`.
- `apps/web/app/components/useConversationManager.ts` — epoch guard against stale restores; auth-init-aware clearing; epoch bumps on create/select/delete/new-chat/restore/logout.
- `apps/web/app/components/PinnedPage.tsx` — uses `useConversationContext()`.

Environment note: `pnpm-lock.yaml` is modified as a side effect of `pnpm install` dependency repair; `package.json` unchanged. No database schema changes were made. No files were deleted. No C++ changes were made.

## D. Button Audit Matrix (verified subset)

| Control | Location | Expected | Actual | Fix | Test |
|---|---|---|---|---|---|
| Homepage Send | MainContent | Submit + navigate + auto AI reply | Works, 1 request | ChatInterface fix | PASS |
| Chat Send / Cancel | ChatInterface | Send or cancel in-flight | Works; disabled while typing | submitMessage guard | PASS |
| New Chat (sidebar/history) | Sidebar/HistoryPage | Fresh conversation | Fresh conv verified | epoch + context | PASS |
| History row click (Resume) | HistoryPage | Open exact conversation | selectConversation + nav chat | shared context | PASS (conv restore verified via refresh test) |
| Pin/Unpin menu | HistoryPage/PinnedPage | Persist is_pinned | Works; API 200, UI updates, refresh-safe | PinnedPage context fix | PASS |
| Rename/Delete/Share dialogs | History/Pinned | Open dialogs | Handlers wired | none needed | NOT TESTED end-to-end |
| Profile/Settings/Logout menus | page.tsx/Sidebar | Open dialogs | Wired | none | NOT TESTED |
| Avatar / Live Voice controls | ChatInterface/VoiceSession* | Voice session states | Code exists; not runtime-tested this session | none | NOT TESTED |

Full button matrix for every control was NOT completed; untested items are marked NOT TESTED, not PASS.

## E. Chat and History Verification

- Homepage→Chat: PASS — one click, one `/api/v1/ai/chat` request, user+assistant messages, Bengali/English/Banglish-capable input path, guest + authenticated.
- New Chat isolation: PASS — second homepage submit created a new conversation ID, zero prior context messages sent, old messages absent.
- Resume (History row): PASS by code path + refresh persistence test; dedicated Resume click test partially covered (conversation restore verified).
- Pin: PASS — browser History → Pin → Pinned section shows conversation; direct API `PATCH .../pin` 200 with `is_pinned:true`; `GET /conversations/pinned` returns it.
- Unpin: PASS — same endpoint with `is_pinned:false` returns 200; pinned list empties; conversation remains in History.
- Resume from Pinned: PASS — opened exact conversation, 4 messages restored in Chat.
- Persistence/refresh: PASS — after reload, last active conversation and messages restored (fixed auth-init wipe).

## F. Avatar and Live Voice Verification

NOT TESTED this session. `VoiceSessionManager`/`VoiceSessionOverlay` exist and ChatInterface wires start/end states, but microphone permission, speech capture, TTS playback, and animation sync were not runtime-verified. No changes were made to voice code.

## G. AI Brain Status

- Service: `http://localhost:8000` (`nexusai-brain`), healthy.
- Loaded model (via `/model/status`): `NexusAI Core-01`, checkpoint `packages/ai-core/models/checkpoints_core01_run3/checkpoint_final.pt`, 8,842,560 parameters, vocab 8000, max_len 512, device CPU.
- Inference path: `main.py /inference` → safety guard → `model_router.brain.respond` → deterministic handlers / tool / neural generator / fallback. Metadata (`provider`, `responseSource`, `neuralRan`, `modelUsed`) is returned and was accurate in tests (e.g., `DETERMINISTIC_HANDLER` neuralRan=false; `FALLBACK` neuralRan=true).
- Known limitations: many intents resolve deterministically or via fallback; neural generation quality not benchmarked; Bengali neural output quality unverified.

## H. Multi-Model Architecture

Existing `model_router`/`model_registry` provide partial orchestration (registry load, routing, fallback). Specialized models (academic/reasoning/decision/math/creative) are NOT implemented. No fake multi-model behavior was added. Recommendation: extend `model_registry` + router with task classifiers and NexusAI-owned checkpoints only; resource-aware sequential execution on CPU.

## I. Python + C++ Performance

Baseline observed (browser tests): greeting deterministic ~9–51 ms; neural/fallback responses ~0.8–5.2 s end-to-end including API+DB; model load triggered lazily via `/model/status` (loaded successfully, exact load time not measured). No C++ bottleneck proven; tokenizer/tensor ops not profiled. C++ integration NOT justified yet — needs profiling evidence first.

## J. Testing Matrix

- PASS: web typecheck; homepage EN/BN/rapid/auth-new-conv/existing-chat/refresh/mobile (8/8 custom Playwright checks).
- FAIL: none in targeted scope.
- NOT TESTED: full monorepo test suite, production build, worker service, voice/avatar runtime, exhaustive button matrix, AI quality benchmark suite, C++ path.
- BLOCKED: none.

## K. Desktop and Mobile Results

Desktop (default viewport): homepage, chat, history, pinned pages exercised via Playwright. Mobile 390×844: homepage→chat submit PASS. Tablet/smaller viewports NOT TESTED.

## L. Security and Repository Safety

- Auth uses HTTP-only cookies; conversation endpoints require `authMiddleware`; user isolation enforced by `account_id` in repository queries.
- No secrets exposed in report. No destructive DB operations. No schema changes. Git working tree was already heavily modified before this session; our changes are limited to the four files above (plus pnpm-lock side effect). No push performed.

## M. Remaining Problems

1. Exhaustive button audit incomplete — MEDIUM.
2. Avatar/Live Voice unverified — MEDIUM.
3. Neural response quality unbenchmarked — MEDIUM.
4. pnpm-lock.yaml modified by install — LOW — review/revert if undesired.

## N. Training Readiness

- Core architecture: checkpoint loads and serves; ready for evaluation, not proven "intelligent".
- Multi-model architecture: design only; not ready.
- Datasets/tokenizer/training pipeline: not re-validated this session.
- Hardware: CPU-only inference works; training readiness unknown/likely insufficient for large runs.
- Must complete before training: benchmark suite, dataset validation, explicit user authorization.
- Training status: NOT STARTED.

## O. GitHub Status

No GitHub push was performed.
