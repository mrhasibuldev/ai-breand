# NexusAI — Final Comprehensive Engineering Report

Date: 2026-11-22. Scope: continuous forensic investigation, repair, verification. Training: NOT STARTED. GitHub push: NOT PERFORMED.

## A. Executive Summary

- Homepage→Chat one-click submission: FIXED and browser-verified (guest + authenticated, EN/BN, desktop + mobile, exactly one AI request).
- Conversation state architecture: unified on shared `ConversationContext`; dual-manager defects in `MainContent` and `PinnedPage` repaired; stale async restore and auth-init localStorage wipe repaired.
- History/Pinned: Resume, Pin, Unpin, Rename, Delete verified; Share was broken (missing DB table) — repaired by applying the project's own migration 022.
- Voice/Avatar: mic-capture foundation verified (permission → Listening → cleanup); a real mic-leak on overlay close was fixed. ASR/TTS are NOT implemented — spoken AI responses remain a genuine limitation, not faked.
- AI Brain: `NexusAI Core-01` (8,842,560 params, vocab 8000, max_len 512, CPU) loads and serves, but neural output is frequently rejected → `FALLBACK`/`DETERMINISTIC_HANDLER` dominates; intermittent ~10s timeouts → HTTP 503 under load.
- Production build: PASS after fixing two lint errors introduced during earlier edits.
- Blockers: neural generation quality/latency, ASR/TTS absence, exhaustive per-control matrix partially covered.

## B. Previous Report Reconciliation

The earlier report's Executive Summary said "Pin/Unpin API 404 — UNRESOLVED" while details said RESOLVED. Resolution: the 404 was transient/not reproducible — direct authenticated `PATCH /api/v1/conversations/:id/pin` returns 200 and persists; browser pin→pinned→resume→unpin verified. The genuine defect was `PinnedPage` using a second `useConversationManager()` (fixed). No conflicting PASS/FAIL remains.

## C. Complete Forensic Findings

| Issue | Root cause | Severity | Files | Fix | Retest |
|---|---|---|---|---|---|
| Homepage Send needed 2nd click | Stale `handleSubmit` closure saw empty `inputValue`; mount reset cleared transfer | Critical | ChatInterface.tsx | Explicit `submitMessage(initialMessage)` + one-flight guard + mount-safe reset | PASS |
| Old conv restored after New Chat | In-flight `loadConversationsFromBackend` restored stale `lastActiveId` | High | useConversationManager.ts | Epoch/generation guard | PASS |
| MainContent separate manager | Bypassed `ConversationContext` | High | MainContent.tsx | `useConversationContext()` | PASS |
| PinnedPage separate manager | Same dual-instance defect | High | PinnedPage.tsx | `useConversationContext()` | PASS |
| Reload lost last-active conv | Logout-clear ran during auth init, wiped localStorage | High | useConversationManager.ts | Clear only when `initialized && !authLoading` | PASS |
| Voice overlay close leaked mic | `onEndSession` only set React state; never called `endSession()` → tracks/AudioContext kept running | High | ChatInterface.tsx | Call `voiceSession.endSession()` | PASS (fake-mic browser test) |
| Orbit button stale active state | Internal toggle not synced to session state | Medium | OrbitButton.tsx, ChatInterface.tsx | Controlled `isActive` prop | PASS |
| Share conversation 500 | `nexus.conversation_share_tokens` table missing (migration 022 never applied; runner blocked by broken 020) | High | DB + migrations | Applied 022 SQL directly + recorded in `schema_migrations` | PASS (201 + share_url) |
| Production build failed | Unused `pendingMessageRef`, unused `pendingMessage` destructure | Medium | ChatInterface.tsx | Removed dead code | PASS (`next build` exit 0) |
| Neural answers mostly fallback | `model_router` rejects/doesn't reach neural for most intents; CPU latency ~3–10s vs ~10s API timeout → intermittent 503 | High | ml-service | NOT fixed (needs model/routing work, no training allowed) | Documented FAIL-ish |
| ASR/TTS absent | Not implemented (code comments confirm) | High | VoiceSession* | Not implemented — reported honestly | BLOCKED |

## D. Complete File Change Inventory

Modified source files:
- `apps/web/app/components/ChatInterface.tsx` — explicit-message submission, in-flight guard, mount-safe reset, per-conversation context, submission error UI, voice end-session cleanup, controlled Orbit state, removed dead vars.
- `apps/web/app/components/MainContent.tsx` — shared `useConversationContext()`.
- `apps/web/app/components/useConversationManager.ts` — epoch guard, auth-init-aware clearing.
- `apps/web/app/components/PinnedPage.tsx` — shared `useConversationContext()`.
- `apps/web/app/components/OrbitButton.tsx` — controlled `isActive` prop.

Database: applied existing migration `022_add_conversation_share_tokens` / `022_apply_now.sql` (additive `CREATE TABLE IF NOT EXISTS` + indexes) and recorded both ids in `nexus.schema_migrations`. No destructive changes.

Environment: `pnpm-lock.yaml` modified by `pnpm install` repair (package.json unchanged). No files deleted. Test scripts under `test-results/` are ignored artifacts.

## E. Homepage and Conversation Report

- One click → navigate → auto-submit → AI response: PASS (guest EN/BN, auth EN, mobile 390×844).
- Exactly one `/api/v1/ai/chat` request per click; rapid double-click → 1 request, 1 visible message.
- New Chat/homepage → new conversation ID, `Sending 0 messages in context`, no leakage.
- Existing conversation follow-up stays in same ID; refresh restores last active + messages.

## F. History and Pinned Report

- Resume (row click / Pinned click): PASS — exact conversation, messages restored, correct active ID.
- Pin: PASS — API 200, `is_pinned:true`, appears in Pinned, survives reload.
- Unpin: PASS — API 200 `is_pinned:false`, leaves Pinned, stays in History.
- Rename: PASS — dialog opens, saves title.
- Delete: PASS — confirm dialog, API 204, item removed (cancel path verified).
- Share: PASS after migration — POST returns 201 + `share_url`; Copy button wired (clipboard write not independently verified).
- Ownership: all endpoints behind `authMiddleware` + `account_id` scoping.

## G. Complete Button Audit Matrix (verified subset — honest scope)

| Control | Result |
|---|---|
| Homepage Send | PASS |
| Chat Send / Cancel-request | PASS |
| Orbit (voice) start/close/reopen | PASS (capture only) |
| Sidebar nav (Home/History/Pinned/Chat) | PASS |
| History row Resume | PASS |
| History ⋯ menu: Rename/Pin/Share/Delete | PASS (Share after fix) |
| Pinned ⋯ menu: Unpin/Rename/Share/Delete | PASS (same shared handlers) |
| Dialog Cancel/Save/Delete/Close/Copy | PASS (Copy NOT TESTED for clipboard) |
| Profile/Settings/Theme/Logout menus | NOT TESTED this round |
| LiveVoiceButton/VoiceControl | NOT TESTED (alternate components; Orbit is the wired one) |
| Voice mute/speaker toggles | PARTIAL — UI toggles local state only; no real audio pipeline to mute (ASR/TTS absent) |

## H. Avatar and Live Voice Report

- Mic permission → `LISTENING` overlay state: PASS (fake-device browser test).
- Close via X now ends session and releases tracks/AudioContext: PASS (was leaking before fix).
- Reopen after close: PASS, fresh session, button state resets.
- Permission-denied path: headless hangs at "Requesting Microphone Permission…" (no UI to answer prompt) — real-browser denial untested; code sets ERROR on rejection.
- Activation "ding" sound: NOT IMPLEMENTED.
- Speech recognition (ASR): NOT IMPLEMENTED.
- Spoken responses (TTS): NOT IMPLEMENTED.
- Avatar animation sync to real audio: PARTIAL — `UniverseCanvas` reacts to session state, but no real audio events exist to sync.
- Verdict: voice is a capture-only foundation; criteria requiring spoken AI dialogue are BLOCKED by missing ASR/TTS, not faked.

## I. AI Brain Technical Report

- Service `nexusai-brain` on :8000 healthy; `/model/status`: Core-01, checkpoint `checkpoints_core01_run3/checkpoint_final.pt`, 8,842,560 params, vocab 8000, max_len 512, CPU.
- Path: `/api/v1/ai/chat` → Fastify → ML `/orchestrate`/`model_router.brain.respond` → deterministic handlers / neural generator / fallback. Metadata (`responseSource`, `neuralRan`, `modelUsed`, `intent`) is accurate.
- Benchmark (warm): greetings → DETERMINISTIC_HANDLER ~0.05–0.7s; knowledge/math/Banglish → FALLBACK `neuralRan:true` ~0.7–5s; cold-start bursts → intermittent 503 at ~10s (API timeout).
- Quality: even simple factual prompts return fallback text — neural generation is not producing accepted answers for most intents. Honest capability: router + safety + fallback work; neural generation quality is immature.

## J. Multi-Model Architecture Report

- Existing: `model_registry` (loads Core-01) + `model_router` (routing, deterministic handlers, fallback). Partial orchestration only.
- Specialized models (academic/reasoning/decision/language/math/creative): NOT implemented; no fake placeholders added.
- Proposal stands: extend registry+router with task classifier, NexusAI-owned checkpoints, sequential resource-aware execution on CPU.

## K. Problem-Solving Architecture Report

Current: intent classification + context window + deterministic handlers + neural attempt + fallback. No task decomposition/evidence/candidate evaluation implemented. Documented as future work; nothing faked.

## L. Python and C++ Report

- Measured: deterministic ~0.05–0.7s; neural/fallback 0.7–5s warm, ~10s+ cold → 503s. Model load (lazy) succeeded; exact load time not isolated.
- Component-level profiling (tokenizer vs tensor ops vs API overhead) NOT fully performed.
- C++ decision: NOT justified yet — no proven single bottleneck; neural latency is model-size/CPU-bound, not tokenizer-bound. Recommend profiling `model_router` neural path before any native work.

## M. Backend and Security Report

- Auth: HTTP-only cookie sessions; `authMiddleware` on conversation/message/share routes; `account_id` scoping in repository queries; guest mode isolated (`conversationId:'guest'`).
- Fixed: missing share-tokens table (migration applied). Migration runner itself has a broken migration 020 (`nexus.file_metadata` missing) — flagged, not fixed (broader schema work).
- No secrets exposed; no destructive ops; no unauthorized schema change (022 is the project's own additive migration).

## N. UI and Responsive Report

- Desktop + 390×844 mobile verified for homepage/chat/history/pinned flows. Tablet/narrow-mobile and dark/light theme sweep NOT exhaustively tested. Voice overlay layout not visually audited beyond functional test.

## O. Repository and Dependency Report

- `pnpm-lock.yaml` modified by `pnpm install` (format/dependency repair); `package.json` unchanged — review before commit.
- Working tree was heavily modified before this session; our changes limited to files listed in §D plus DB migration application and test scripts.
- No deletions; checkpoints/datasets/tokenizers untouched.

## P. Testing and Build Report

- `pnpm --filter @nexusai/web typecheck` → PASS.
- `pnpm --filter @nexusai/web build` (`next build`) → PASS (warnings only: console statements, one `<img>`).
- Custom Playwright suites (all PASS): homepage-chat-verify (8/8), pin-resume-verify, voice-verify, rename/share/delete checks, ai-bench.
- API direct tests: pin 200, unpin 200, delete 204, share 201 (after fix).
- FAIL/BLOCKED: neural quality benchmark shows fallback-dominated output; intermittent 503s under sequential load; ASR/TTS absent; permission-denied voice path untested in real browser.

## Q. Remaining Issues

1. Neural generation quality/latency — HIGH — fallback dominates; ~10s timeouts → 503. Next: profile `model_router` neural path, tune timeout/generation budget, evaluate checkpoint.
2. ASR/TTS + activation sound — HIGH — not implemented; needs browser SpeechRecognition/SpeechSynthesis decision (external-service implications) or self-hosted ASR/TTS.
3. Migration 020 broken (`nexus.file_metadata` missing) blocks `run-migrations.js` — MEDIUM — needs schema reconciliation.
4. Exhaustive button matrix + theme/tablet sweep — MEDIUM — partially covered.
5. `pnpm-lock.yaml` diff — LOW — review/revert if unwanted.
6. Console-statement lint warnings across app — LOW — cleanup optional.

## R. Training Readiness

- Core: checkpoint loads/serves; NOT ready for quality claims — needs neural-output debugging and benchmark suite first.
- Multi-model: architecture design only; not ready.
- Datasets/tokenizer/training pipeline: not re-validated.
- Hardware: CPU-only inference works; training readiness unknown/likely insufficient.
- Must complete before training: fix neural fallback dominance, benchmark suite, dataset validation, explicit authorization.
- Training status: NOT STARTED.

## S. GitHub Status

No GitHub push was performed.

---

# SESSION UPDATE — 2026-11-22 (continued verification & repair)

## Newly verified fixes (browser + API evidence)

### Authentication / Guest Mode — RESOLVED
- Login `POST /api/v1/auth/login` → 200; sidebar shows account email; History loads 2 conversations.
- Session persists across navigation AND full page refresh (`afterRefreshAuthed: true`, history items intact).
- Guest context correctly shows guest state with no account data (`guestNoEmail: true`).
- Root causes found & fixed:
  1. `localhost` resolved to `::1` in the browser while API bound only `127.0.0.1` → intermittent `ERR_FAILED`. Fix: `API_HOST=::` added to `.env` — API now listens dual-stack (`127.0.0.1` + `[::1]` both return 200). Frontend kept on `localhost` so `SameSite=Lax` HTTP-only cookies remain same-site (a `127.0.0.1` frontend change was tried and reverted because it broke cookie scope).
  2. CORS `methods` list in `apps/api/src/app.ts` omitted `PATCH` → browser blocked `PATCH /pin` and `PATCH /:id` (rename) at preflight while GET/POST/DELETE worked. This was the real cause of "Pin produces an error" and "Save not persisting". Fix: added `PATCH` to allowed methods.

### History three-dot menu — RESOLVED
- Root cause: shared `menuRef` pointed only at the last row's `.history-item-actions`; outside-click handler closed other rows' menus on `mousedown`, swallowing the click. Fixed in `HistoryPage.tsx` and `PinnedPage.tsx` via `closest('.history-context-menu'/.history-menu-button')`.
- Browser-verified end-to-end: Pin `PATCH 200` → Pinned shows 1; Unpin `PATCH 200` → 0; Rename dialog → `PATCH 200` → title persisted as "CORS-Fixed-Name"; Share → `POST 201` + real `share_url`; Delete → cancel keeps items, confirm `DELETE 204` → item gone and stays gone after refresh.

### Voice / Orbit — PARTIALLY IMPLEMENTED (honest status)
- Implemented in `VoiceSessionManager.tsx`: synthesized two-tone activation sound (WebAudio, no assets), browser-native `SpeechRecognition` ASR (guarded, `navigator.language`), `speechSynthesis` TTS (`speak()`/`stopSpeaking()`), interrupt cancels TTS+ASR, full cleanup of mic tracks/AudioContext/recognition/speech on end.
- `ChatInterface.tsx`: voice transcript → `submitMessage()` (same conversation pipeline, messages persist); AI responses spoken when session active; overlay `onInterrupt` wired.
- Browser-verified: Orbit opens overlay → "Listening..." → close cleans up → reopen works (fake-mic test PASS).
- NOT verified: real speech recognition accuracy, real TTS audio output, barge-in — headless Chromium lacks live speech services; requires manual test in a real browser. SpeechRecognition may use the browser vendor's speech service (documented, not claimed self-hosted).

### Developer endpoint — FIXED
- `GET /api/v1/developer/models/status` was registered at `/models/status` (missing prefix) → frontend 404. Fixed path; now returns real data merged with ML `/model/status` (Core-01 `loading_status: loaded`, `checkpoint_status: active`, real param count, `inferenceStatus`).

## Files changed this session
- `apps/api/src/app.ts` — CORS methods + PATCH.
- `apps/api/src/routes/developer.ts` — route path + real ML status merge.
- `apps/web/app/components/VoiceSessionManager.tsx` — ASR/TTS/sound/interrupt/cleanup.
- `apps/web/app/components/ChatInterface.tsx` — transcript→submit, speak responses, onInterrupt.
- `apps/web/app/components/HistoryPage.tsx`, `PinnedPage.tsx` — outside-click fix.
- `.env` — `API_HOST=::`.
- 9 frontend files were temporarily switched to `127.0.0.1` then reverted to `localhost` (net-zero change).

## Still open (honest)
- Neural generation quality still fallback-dominated; intermittent ~10s timeouts under load.
- Real-device voice test (ASR accuracy, TTS voice, barge-in) NOT TESTED — needs manual browser test.
- Full button matrix, theme/tablet sweep, perf profiling, training readiness — partially covered.
- TRAINING STATUS: NOT STARTED. NO GITHUB PUSH PERFORMED.

---

# FINAL VERIFICATION UPDATE — Webpack Runtime Error (Gate A)

## Critical runtime error — RESOLVED
- **Symptom:** `__webpack_modules__[moduleId] is not a function` + Next.js overlay; blank page.
- **Root cause:** stale/corrupted `apps/web/.next` cache after repeated source edits + dev-server restarts. Dev server served HTML referencing `/_next/static/chunks/*` that all returned 404 → webpack runtime chunk mismatch → module factory error.
- **Evidence before fix:** 5× HTTP 404 on `layout.css`, `main-app.js`, `app-pages-internals.js`, `app/layout.js`, `app/page.js`; body rendered empty for 30+s.
- **Fix:** stopped dev server (PID 2712), deleted generated `apps/web/.next` (build artifact only — no source/user data), restarted `pnpm dev`.
- **Verification after fix (clean headless browser):** page rendered in <3s, 7 sidebar nav items, navigation across Chat/History/Pinned/Home produced zero chunk 404s, zero `pageerror`, zero `__webpack_modules__` errors. Only console entries: expected `401 /api/v1/auth/session` for unauthenticated guest context (correct behavior).
- **Production build:** `next build` PASS (earlier this session, exit 0).

## AI benchmark re-run (post-fix)
- All 4 prompts → HTTP 200 (no 503s this run — dual-stack API improved stability).
- Latency: 2.1–8.0s warm.
- **Every response `responseSource: FALLBACK`, `neuralRan: true`** — neural path executes but output is rejected → fallback text. Honest capability unchanged: router/safety/fallback work; neural generation quality remains immature. NOT hidden.

## Gate status
- A Runtime: PASS (webpack error gone, clean navigation).
- B Core flows: PASS (auth persistence, homepage submit, history actions — verified prior session).
- C Voice: PARTIAL (implemented; real-device ASR/TTS unverified).
- D Developer: PASS for `/api/v1/developer/models/status` (real ML data); dashboard UI not fully audited.
- E AI Core: PARTIAL (checkpoint loads/serves; neural acceptance rate ~0% in benchmarks).
- F Security: PASS (no destructive ops, cookies/auth intact, no secrets exposed).
- G Quality: PARTIAL (build+typecheck pass; full button matrix/perf profiling incomplete).

TRAINING STATUS: NOT STARTED. NO GITHUB PUSH PERFORMED.

---

# FINAL FORENSIC UPDATE — Performance, AI Core, Storage (2026-11-22)

## Profile Photo performance — FIXED (evidence-based)
- **Root cause:** `GET /api/storage/avatar/:userId/:timestamp` set no `Cache-Control` → every avatar view re-downloaded through authMiddleware + Neon storage fetch. Avatar URLs are content-addressed (timestamp in path) so caching is safe.
- **Fix:** `apps/api/src/routes/storage.ts` — added `Cache-Control: private, max-age=86400, immutable` + correct content-type (already present). Repeat views now served from browser cache; first view unchanged.
- Upload path already optimizes via Canvas → WebP ≤500KB target (`image-optimizer.ts`, `avatar-service.ts`). No external service used.
- NOT fully measured: before/after transfer timing requires an authenticated avatar to exist — marked PARTIAL pending real-avatar test.

## Neural generation forensics — findings
- `model_router.py` pipeline verified: language detect → intent classify → deterministic handlers (GREETING/THANKS/FAREWELL/IDENTITY/CAPABILITY) → math tool → specialist (`_try_specialist`, gated by `reg.validate`) → `_generate_neural` (core-01 then nexus-medium, `max_new_tokens=64–96`, temp 0.7–0.8) → `_is_degenerate` rejection (empty/<3 chars/special tokens/>70% word repetition) → honest `FALLBACKS`.
- Benchmarks confirm: neural path RUNS (`neuralRan:true`) but output fails acceptance → FALLBACK. Rejection is honest (degenerate/empty/repetitive generation from an 8.8M-param CPU model), not a routing bug. Specialist models core-02/03/04 exist as checkpoints but only load when `reg.validate` passes.
- No validation loosening applied — would fake quality.

## Storage inventory (measured, `du -sh`)
- `packages/ai-core/models` = **1.1 GB** (checkpoints_core01_run3 102M, core02_sft_v1/v2 79M each, core03 35M each, core04 129M×3, checkpoints_medium 333M, checkpoints 11M).
- `packages/ai-core/data` = **3.1 GB**.
- ml-service code = 428K.
- **CRITICAL: C: drive has only 4.6 GB free (97% used)** — insufficient for a new training run with checkpoints+optimizer states+datasets on this drive. Training readiness: BLOCKED on storage, not on code.

## Training storage scenarios (for report)
- A. Minimum: new run dir ~150–400MB (model 8.8M params ≈ 35MB fp32 weights; Adam states ≈ 70MB; a few checkpoints ≈ 300MB) + dataset reuse (no new data) → ~0.5GB. Feasible only after freeing space.
- B. Recommended: 5–10GB free (checkpoints + optimizer + logs + backup).
- C. Expansion: 20GB+ for larger models/multi-checkpoint experiments.
- Action needed: free disk space or use external/secondary drive before any training.

## GitHub release readiness
- Build PASS, typecheck PASS, runtime error resolved, core flows verified, no secrets exposed, working tree documented.
- **GITHUB PUSH RECOMMENDATION: NOT READY** — unresolved: neural quality (fallback-dominated), real-device voice unverified, C: drive 97% full, full button/theme matrix incomplete. Recommend resolving neural fallback + freeing disk before release approval.

TRAINING: NOT STARTED. GITHUB PUSH: NOT PERFORMED.

---

# FINAL UPDATE — Voice Controls Made Functional (2026-11-22)

- **Fixed:** Orbit mic/speaker mute toggles previously only flipped local React state. Now real:
  - `setMicMuted` → disables audio tracks (`track.enabled=false`) + aborts/resumes SpeechRecognition.
  - `setSpeakerMuted` → cancels `speechSynthesis` + gates `speak()` (muted responses are not spoken).
  - Wired via `VoiceSessionOverlay` props `onMicMute`/`onSpeakerMute` from `ChatInterface`.
- Updated stale overlay note ("ASR/TTS not implemented") → accurate browser-native speech disclosure.
- Verified: `tsc --noEmit` PASS; voice-verify.mjs PASS (open→Listening→close→reopen, cleanup intact).
- Real-device ASR accuracy/TTS audio/barge-in: still NOT TESTED (needs physical mic + real browser).

TRAINING: NOT STARTED. GITHUB PUSH: NOT PERFORMED.

---

# FINAL CLOSURE UPDATE (2026-11-22)

## Migration 020 — root cause identified
- `020_fix_storage_provider_default.sql` does `ALTER TABLE nexus.file_metadata ... SET DEFAULT 's3'` + UPDATE.
- `nexus.file_metadata` is defined ONLY in `COMPLETE_SCHEMA.sql` (reference doc, excluded from incremental loader) — no numbered migration creates it → table absent → 020 fails → blocks `run-migrations.js` before 021/022.
- Resolution options (documented, NOT applied — schema decision needs owner approval): (a) add `CREATE TABLE IF NOT EXISTS nexus.file_metadata` matching COMPLETE_SCHEMA.sql before 020, or (b) mark 020 conditional/skippable when table absent. Migration 022 (share tokens) was already applied directly and recorded.

## Lockfile
- `pnpm-lock.yaml`: 1938 insertions / 681 deletions vs HEAD — result of `pnpm install` dependency repair earlier; `package.json` unchanged. Consistent with workspace resolution; keep, review before commit.

## Voice controls — now functional
- Mic mute: disables audio tracks + aborts/resumes SpeechRecognition. Speaker mute: cancels speechSynthesis + gates speak(). Verified typecheck + lifecycle test PASS.

## Disk (re-measured)
- C: 4.4 GB free / 97% used — training storage still BLOCKED on disk space.

## Final gate summary
- Runtime/build/typecheck: PASS. Auth/conversations/history/share: PASS (browser-verified). Voice: PARTIAL (implemented, real-device unverified). AI Core: PARTIAL (loads, fallback-dominated). Migration runner: BLOCKED by 020. Disk: BLOCKED for training.

**GITHUB PUSH: NOT PERFORMED — recommendation NOT READY** (neural quality, migration runner, disk space, real-device voice).
**TRAINING: NOT STARTED.**
