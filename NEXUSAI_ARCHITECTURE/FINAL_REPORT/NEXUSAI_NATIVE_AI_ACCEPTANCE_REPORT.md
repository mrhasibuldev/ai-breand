# NexusAI Native AI Acceptance Report

**Project:** NexusAI — Four-Core Native Intelligence  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Deliverable:** 11 (canonical)  
**Status vocabulary:** VERIFIED · NOT VERIFIED · FAILED · BLOCKED

---

## 1. Acceptance Matrix

| # | Requirement | Status | Evidence |
|---|---|---|---|
| 1 | Four-Core identity | **VERIFIED** | Four registry ids, distinct checkpoints, distinct SHAs, measured params |
| 2 | Checkpoint integrity | **VERIFIED** | SHA-256 match; strict load 0 missing/unexpected keys |
| 3 | Tokenizer compatibility | **VERIFIED** | Shared BPE 8k, hash `2fcc6a87…`, vocab 8,000 |
| 4 | Native generation path | **VERIFIED** (ML) / **PARTIALLY VERIFIED** (C7) | In-process + HTTP provenance; C7 source-verified, service not running |
| 5 | No external AI inference in audited path | **VERIFIED** | No SDK/endpoint; local `.pt` only |
| 6 | Production external dependency | **NOT VERIFIED** | `.env` and deployment unavailable; env-overridable URLs |
| 7 | No canned answer substitution | **VERIFIED** (code) | Echo removed, skill neutralized, C7 failure explicit, `ai.ts` fixed; C7 live path not run |
| 8 | Selected model integrity | **VERIFIED** | Manual id honored at router and HTTP; substitution guard added |
| 9 | Guest/logged-in pipeline consistency | **NOT VERIFIED** | Guest-specific runtime not exercised; guest failure path routes to ML |
| 10 | Bengali behaviour | **MEASURED — FAILED** | Only Core-04 writes Bengali (0.93 script ratio); it does not answer the question. Core-01/02/03 ≈0.00–0.16 |
| 11 | English behaviour | **MEASURED — FAILED/WEAK** | Core-01 incoherent/empty 2/8, Core-02 template, Core-03 numbers, Core-04 answers 53% of English prompts in Bengali |
| 12 | Banglish behaviour | **MEASURED — FAILED** | No core produces controlled Romanized Bengali; Banglish handled as a fragment or ignored |
| 13 | Mixed-language behaviour | **MEASURED — FAILED** | Language choice is not driven by the user's input |
| 14 | Pattern/template audit | **EVIDENCE AVAILABLE** | 6-probe + 24-prompt + 15-prompt raw outputs archived; dataset duplication measured |
| 15 | EOS and decoding integrity | **PARTIALLY VERIFIED** | Generation stops and decodes model ids; EOS-reached counter not instrumented |
| 16 | Regression tests | **PASSED 6/6** | `tests/four_core/test_native_independence.py` |
| 17 | Scaling blueprint | **COMPLETE** | `NEXUSAI_MODEL_SCALING_BLUEPRINT.md` |
| 18 | Training performed | **NO** | No training command run |
| 19 | Checkpoint modified | **NO** | Read-only load; mtimes unchanged |
| 20 | Retrieval context injection | **IMPLEMENTED · UNIT VERIFIED** | `_format_retrieval_context` prepends local hits; trace flags; live end-to-end **NOT VERIFIED** (B8) |
| 21 | Evaluation gate | **IMPLEMENTED · ALL FOUR CORES FAIL** | 6-probe gate, thresholds documented; not yet enforced in live routing (B9) |
| 22 | Conversation acceptance | **FAILED 0/4** | 15 prompts/core; passes 2/11 (Core-01), 0/11 (Core-02/03), 2/11 (Core-04) |
| 23 | Multi-turn acceptance | **FAILED 0/6** | 3 dialogues × 4 cores; 0 context-retention checks pass |
| 24 | Dataset root causes | **MEASURED** | Core-02 944 unique prompts / 250 answers; Core-03 462 unique answers; Medium 1,449 Bangla docs, English OOD |

## 2. Changes Made (all targeted)

1. `packages/ai-core/models/production/current.json` — corrected pointer/label/params (B2).
2. `packages/ai-core/skills/conversation_skill.py` — no canned text (B4).
3. `packages/ai-core/central_brain/central_brain.py` — explicit failure after native generation failure (B4).
4. `apps/api/src/routes/ai.ts` — C7 `success:false`/empty no longer shown as an answer (B4).
5. `packages/ai-core/ml-service/main.py` — no silent model substitution for explicit selection (B3).
6. `packages/ai-core/ml-service/model_router.py` — template-leak output rejected (B5).
7. `packages/ai-core/tests/four_core/test_native_independence.py` — regression tests.
8. `packages/ai-core/ml-service/main.py` — retrieval context prepended to the native prompt and traced (B8).
9. `packages/ai-core/evaluation/quality_gate.py` — 6-probe promotion gate (B9).
10. `packages/ai-core/evaluation/four_core_conversation_benchmark.py` — conversation/language/multi-turn benchmark.
11. New eval artifacts: `four_core_acceptance_20261207.json`, `four_core_pattern_probe_20261207.json`, `four_core_conversation_benchmark_20261207.json`, `quality_gate_20261207.json`.

No training, checkpoint, tokenizer, database migration, deployment or push.

## 3. What Was Not Achieved

- **Answer quality (B1)** is not acceptable. This is a training problem; the mission prohibits training. No code fix can make an 8.97M undertrained checkpoint coherent.
- **Core-03 arithmetic, Core-02 templates, Core-04 relevance** require data/training; root causes are now measured (dataset duplication and answer-distribution collapse).
- **Live C7 service and production env** were not available, so end-to-end production independence is NOT VERIFIED.
- **Multi-turn retention** is now measured and fails 0/6 per core; no core carries context across turns.
- **Banglish** is not demonstrated by any core.
- **Retrieval** is wired as prompt input and unit-verified, but no test proves a model uses the injected context to answer.

## 4. Acceptance Threshold (proposed and applied)

A core is conversationally accepted only if all hold: empty rate ≤ 0.20; unique-output ratio ≥ 0.50; known-template rate ≤ 0.20; no prompt echo; Bengali script present for Bengali prompts; at least one context-retention check passes across multi-turn.

| Core | Empty | Unique | Checks | Multi-turn | Result |
|---|---|---|---|---|---|
| Core-01 | 2/15 | 14 | 2/11 | 0/6 | **FAIL** |
| Core-02 | 0/15 | 7 | 0/11 | 0/6 | **FAIL** |
| Core-03 | 0/15 | 9 | 0/11 | 0/6 | **FAIL** |
| Core-04 | 0/15 | 13 | 2/11 | 0/6 | **FAIL** |

## 5. Overall Acceptance

**NOT ACCEPTED as a trustworthy conversational AI.** The engineering integrity goals — identity, checkpoints, tokenizer, native path, no external provider, no canned substitution, model selection, regression tests, scaling plan — are met or partially met. The capability goal — models that actually answer well — is not met and is explicitly recorded as open.

No false completion. No fake benchmark. No hidden fallback. No external inference. No training in this phase.
