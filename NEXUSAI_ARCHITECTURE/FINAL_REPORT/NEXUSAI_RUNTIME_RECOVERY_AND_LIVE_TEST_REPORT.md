# NexusAI — Four-Core Runtime Recovery & Live Test Report

**Project:** NexusAI — Four-Core Native Intelligence
**Owner:** HASIBUL ONLY
**Date:** 2026-12-08
**Scope:** Repair proven software defects, run the full local stack, and test the real browser-to-model path.
**Evidence:** live HTTP responses, Puppeteer browser runs against `http://localhost:3000`, `eval_reports/quality_gate_20261208.json`, `eval_reports/four_core_conversation_benchmark_20261208.json`.

**Boundary:** No training, fine-tuning, checkpoint change, tokenizer change, dataset edit, or database migration was performed. All model hashes below are unchanged.

---

## A. Executive Summary

- The four services now run locally and pass health checks: Web `:3000`, API `:4000`, ML `:8000`, C7 `:8003`.
- The browser chat path was exercised against every core. An explicit model choice is now honored end to end and reported as `modelUsed` plus a `Neural:` provenance line.
- Four real routing defects were found and fixed: the web selector sent derived names instead of registry ids; the API hid explicit selections behind a C7 call that ignored them; C7 could not carry a model id and could not load SFT cores; guest chats were rejected by C7's UUID check.
- One honesty defect was found and fixed: an empty/failed ML result was shown as a normal bubble reading "No response from AI". Failures now render an explicit error state and are never persisted as answers.
- Retrieval was wired but never initialized on the live path. The ML service now loads the local index when a query requires search. The index currently holds 5 documents, so the current-events probe returned 0 hits; live grounding remains unverified.
- **Runtime verdict:** the application is LIVE READY locally (health checks + browser flow pass).
- **Model verdict:** NOT ACCEPTED. Conversation checks are 2/11, 0/11, 0/11, 2/11; multi-turn 0/6 for all cores; the promotion gate fails all four cores with unchanged thresholds. The stack is honest, not smart.

---

## B. Root-Cause Findings

Verified against current source and live processes, not assumed from earlier reports.

| ID | Finding | Evidence | Classification | Status |
|---|---|---|---|---|
| B1 | Chat did not reliably reach the native model; C7 was the first attempt, then a fallback. Model quality is independently poor. | `ai.ts` C7-first path; live browser outputs | Architecture + model | Routing fixed; quality FAIL |
| B2 | Production pointer previously mislabelled; now points at `checkpoints_core01_run3`, measured 8,973,632 params. | `model_registry.py`; hash `ad515cad…` | Provenance | Resolved |
| B3 | Explicit selection broken at three layers: web derived `core-01` from display name; C7 accepted no `model_id` and hardcoded `nexus-core-01`; C7 loader did not support `nexus_sft`. | live 403/empty; C7 log "loader 'nexus_sft' not yet implemented" | Software | Fixed |
| B4 | Canned conversational echo. | none found in current conversation path; regression `6/6` passes | Historical | Not present |
| B5 | Template leakage in Core-02 model/dataset. | live core-02 template rate 1.00; runtime rejects leak → explicit failure | Data/model | Open |
| B6 | Dataset duplication and `{a}` placeholders. | `NEXUSAI_PATTERN_AND_TEMPLATE_AUDIT.md` | Data | Open |
| B7 | CPU latency, especially Core-04 (large model, long output, no KV cache). | gate load 12.0 s Core-04; browser 2.1–2.5 s/turn | Performance | Open |
| B8 | Retrieval context was never initialized on the live `/orchestrate` path. | search function only called on disabled legacy path | Software | Fixed; live grounding unverified |
| B9 | Quality gate exists but is not enforced in routing. | `quality_gate_20261208.json` all FAIL | Process | Open |
| B10 | C7 had no health endpoint. | `/health` returned 404 before change | Operability | Fixed |
| B11 | Guest chat always failed at C7 because `guest` is not a UUID. | C7 `verify_signed_account` → 400; API log | Software | Fixed by guest routing |
| B12 | Failed generation surfaced as a normal answer ("No response from AI"). | browser: Core-01 multi-turn, Core-02 | Honesty | Fixed |
| B13 | C7 audit rows fail RLS for accounts absent from the database. | C7 log: `new row violates row-level security policy for table "audit_log"` | Data/permissions | Recorded, non-blocking |

---

## C. Changes Implemented

Only code and documentation were modified.

| # | File | Change | Why |
|---|---|---|---|
| 1 | `packages/ai-core/ml-service/model_registry.py:166` | `list_models()` returns each registry `id` | Web cannot invent ids from display names |
| 2 | `apps/web/app/components/ChatInterface.tsx:124` | Selector uses `m.id` from the registry | Explicit selection sends `nexus-core-*` |
| 3 | `apps/api/src/routes/ai.ts:105` | Explicit `modelId` and guest chats route directly to `IntelligenceEngine`; C7 remains for authenticated Auto | C7 ignores model ids and rejects `guest` |
| 4 | `packages/ai-core/api/stage_c7_api.py:113,229` | `/tasks` accepts optional `model_id` and passes it into the plan step | C7 direct clients can select a core |
| 5 | `packages/ai-core/central_brain/central_brain.py:549` | Conversation inference uses the plan's `model_id`, defaulting to `nexus-core-01` | Removes hardcoded core |
| 6 | `packages/ai-core/central_brain/native_model_loader.py:80` | `nexus_sft`/`medium` load through the shared ML registry adapter | C7 can run Core-02/03/04 |
| 7 | `packages/ai-core/api/stage_c7_api.py:128` | Unauthenticated `/health` | Operable health check |
| 8 | `apps/web/app/components/ChatInterface.tsx:60–83` | `nativeFailureText()` detects explicit failure codes and empty text; error bubble, not answer; auth failures are not persisted | Never disguise failure |
| 9 | `apps/api/src/intelligence-engine.ts:150` | Removed the invented "No response from AI" sentence | Model text is the only answer |
| 10 | `packages/ai-core/ml-service/main.py:1187` | `load_search_if_needed()` before the search decision | B8 retrieval actually runs |
| 11 | Developer guide | Live request path, startup order, health endpoints | Accurate handoff |

No threshold was changed. Current gate thresholds remain: `max_empty_rate 0.20`, `max_template_rate 0.20`, `min_unique_ratio 0.50`, `min_bn_ratio 0.50`, arithmetic probe `17 + 25 = 42`.

---

## D. Four-Core Results

Browser runs on `http://localhost:3000` (guest mode), Chrome headless, selector value = registry id.

| Core | Request | Displayed answer (verbatim, truncated) | Provenance | Result |
|---|---|---|---|---|
| Core-01 | What is the capital of France? | "The city are some of the United States, which means that the worldwritories…" | Neural: nexus-core-01 | Wrong, incoherent |
| Core-01 | My name is Rahim. Remember it. | "নেটিভ মডেল উত্তর তৈরি করতে পারেনি (nexus-core-01) — GENERATION_ERROR" | error bubble | Explicit failure |
| Core-01 | What is my name? | "1. FIFAP is one of all time to beaching the best place…" | Neural: nexus-core-01 | Wrong; no memory |
| Core-02 | Why does ice float on water? | "নেটিভ মডেল উত্তর তৈরি করতে পারেনি (nexus-core-02) — GENERATION_ERROR" | error bubble | Template leak rejected; explicit failure |
| Core-03 | What is 7 + 5? | "22." | Neural: nexus-core-03 | Wrong |
| Core-03 | Explain how addition works. | "29." | Neural: nexus-core-03 | Wrong |
| Core-04 | What is the capital of Bangladesh? | "Artificial intelligence is the simulation of human intelligence by machines, especially computers." | Neural: nexus-core-04 | Off-topic memorized sentence |
| Core-04 | বাংলাদেশের রাজধানী কী? | "DNA হলো অণু যা জীবদেহে genetic নির্দেশনা বহন করে।" | Neural: nexus-core-04 | Bengali, off-topic |
| Auto | What is the capital of France? | "Gravity is the force that carries genetic instructions in living organisms." | Neural: nexus-core-04 | Wrong; collaborative pick |

API-level verification (separate run) confirmed `modelUsed` equals the requested id for Core-01/02/03/04, and C7 `/tasks` returned Core-03 `"22."` and Core-04's AI sentence when those ids were requested, proving the C7 selection path now works.

Gate (`quality_gate_20261208.json`):

| Core | Empty | Template | Unique | Math | Bengali | Gate |
|---|---|---|---|---|---|---|
| Core-01 | 0.333 | 0.000 | 0.833 | fail | fail | FAIL |
| Core-02 | 0.000 | **1.000** | 0.500 | fail | fail | FAIL |
| Core-03 | 0.000 | 0.000 | 1.000 | fail | fail | FAIL |
| Core-04 | 0.000 | 0.000 | 1.000 | fail | pass | FAIL |

Conversation benchmark (`four_core_conversation_benchmark_20261208.json`): single-turn checks 2/11, 0/11, 0/11, 2/11; multi-turn 0/6 for every core. These match the pre-fix measurements; the repairs changed routing and honesty, not model capability.

---

## E. Runtime Status

All services were started in this order and health-checked. No duplicate instance was started; no unrelated process was terminated.

| Service | Port | Health endpoint | Observed response |
|---|---|---|---|
| ML service | 8000 | `GET /health` | `{"status":"ok","service":"nexusai-brain","model_loaded":false}` |
| Stage C7 | 8003 | `GET /health` | `{"status":"ok","service":"nexusai-stage-c7"}` |
| Fastify API | 4000 | `GET /health/live` | `{"status":"ok","service":"api"}` |
| Fastify API | 4000 | `GET /health/ready` | `{"status":"ready","service":"api"}` |
| API → ML | 4000 | `GET /api/v1/ai/health` | `{"status":"healthy","service":"http://127.0.0.1:8000"}` |
| Next.js web | 3000 | `GET /` | HTTP 200 |

`model_loaded:false` is expected: models load on first request. Ports were free before start. These are local-only addresses; nothing was exposed publicly.

---

## F. Live Test Results

| Test | Result |
|---|---|
| Web page load (desktop 1440×900) | 200, chat reachable via **Chat** nav |
| Model selector options | Auto + Core-01-34M + Core-01 + Medium + Core-02/03/04, values are registry ids |
| Guest chat send/receive | Passed (messages render, provenance renders) |
| Explicit Core-01/02/03/04 | Requested id = executed id in API `modelUsed`; UI provenance matches |
| Auto mode | Runs; collaborative router selects a core; answer quality FAIL |
| Failure handling | Core-02 and one Core-01 turn show explicit error bubble with code; no fake answer |
| Multi-turn | Two-turn Core-01 test ran; no name retention; 0/6 in benchmark |
| Retrieval | Index loads (5 docs); current-events query returned 0 hits; no context injected |
| C7 explicit selection | `/tasks` with `model_id=nexus-core-03` → `"22."`; Core-04 → its sentence |
| Guest profile / auth modal | Opens Log In / Sign Up; no guest crash |
| Orbit control | Present in chat input |
| Mobile viewport 390×844 | Loads with no horizontal overflow (`scrollWidth − clientWidth = 0`) |
| Settings | Not exercised: it is behind authenticated profile access; no credentials were used |

No generated answer was edited, improved, or replaced. The values above are raw outputs.

---

## G. Preservation Audit

| Asset | Expected SHA-256 | Observed | Result |
|---|---|---|---|
| `checkpoints_core01_run3/checkpoint_final.pt` | `ad515cad…` | `ad515cad…` | unchanged |
| `checkpoints_core02_sft_v2/checkpoint_final.pt` | `906d6024…` | `906d6024…` | unchanged |
| `checkpoints_core03_sft_v2/checkpoint_final.pt` | `1ff83fb9…` | `1ff83fb9…` | unchanged |
| `checkpoints_core04_sft_v3/checkpoint_final.pt` | `e4638319…` | `e4638319…` | unchanged |
| `sp_bpe_8k.model` | `2fcc6a87…` | `2fcc6a87…` | unchanged |

- No training, SFT, LoRA, checkpoint write, tokenizer rebuild, dataset edit, or DB migration.
- No external LLM or hosted inference was called. Answers came only from local checkpoints.
- Authentication, guest mode, CSRF protection, and conversation persistence code were not weakened; CSRF still rejects untrusted-origin POSTs.
- No legacy architecture asset was deleted or moved.
- Changes are uncommitted working-tree edits; nothing was pushed.

---

## H. Remaining Blockers

| Blocker | Reality | Impact |
|---|---|---|
| Model quality (B1/B5/B6) | All four cores fail the gate; Core-02 answers from a small template set; Core-04 substitutes memorized sentences; Core-03 arithmetic is wrong ("22." for 7+5) | Cannot claim conversational intelligence |
| Multi-turn | 0/6 every core; assistant turns are not conditioned on history in practice | No context retention |
| Bengali/Banglish | Core-04 emits Bengali script but off-topic; others do not answer Bengali questions | Language capability not demonstrated |
| Search index (B8) | Only 5 documents; current-events queries return 0 hits | Retrieval code runs but cannot ground answers |
| Gate enforcement (B9) | Gate is measured, not enforced before routing/promotion | Regressions can remain live |
| Performance (B7) | Core-04 first load up to 12 s; CPU-only; no KV cache | Slow UX under load |
| C7 audit RLS | Synthetic/unknown account UUIDs cannot write audit rows | Audit gaps for non-account callers |
| Authentication-tested flows | No credentials available, so logged-in chat, Settings, upload, and history were not exercised | Unverified but untouched |
| TypeScript typecheck | Pre-existing errors outside this change set (e.g., `storage.ts`, `hmac-auth.ts`, one `ModelResponse.error` typing) | Does not block `tsx` runtime; should be cleaned separately |

No threshold was lowered to hide any of the above.

---

## I. Owner Handoff

**To operate**

```bash
pnpm dev:ml                                   # :8000
python packages/ai-core/api/stage_c7_api.py   # :8003
pnpm --filter @nexusai/api dev                # :4000
pnpm --filter @nexusai/web dev                # :3000
```

Open `http://localhost:3000` → **Chat** → choose a model → send. Expect honest failures, not polished answers.

**To reproduce the measurements**

```bash
python packages/ai-core/tests/four_core/test_native_independence.py
python packages/ai-core/evaluation/quality_gate.py --out eval_reports/quality_gate_<date>.json
python packages/ai-core/evaluation/four_core_conversation_benchmark.py --out eval_reports/four_core_conversation_benchmark_<date>.json
```

**What is real now**

- Every core loads from its registered checkpoint and generates tokens locally.
- Selection is honored from the UI through the API to the model.
- Failures are explicit; no canned conversational text exists on the native path.
- The web app and all required model services pass health checks and a browser chat flow.

**What is not real yet**

- Conversational intelligence. The models are undertrained and memorization-bound. No software fix can substitute for training data and checkpoint work that the mission forbids in this environment.
- Zero-hit retrieval cannot ground answers.
- Logged-in-only features were not exercised.

**Verdict:** Runtime LIVE READY (local). Native intelligence NOT ACCEPTED (0/4 cores).
