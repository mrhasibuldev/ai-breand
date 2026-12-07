# Engineering Blocker Register — Native AI Independence & Quality

**Project:** NexusAI — Independent Native AI Brain  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Deliverable:** 10 (canonical) — Engineering Blocker Register; incorporates deliverable 7 scaling blockers  
**Canonical visual:** view 22 (`DIAGRAMS/AI_BRAIN/22_engineering_blockers.mmd`)

**Method:** repository inspection only. No checkpoint, tokenizer, model config, database, runtime or deployment was modified. Every blocker below is tied to a file/line, an evaluation artifact, or a runtime probe recorded in `NATIVE_AI_AUDIT_REPORT.md` / `EXTERNAL_AI_DEPENDENCY_AUDIT.md`.

**Field legend (9 required fields):** Problem · Evidence · Root cause · Affected component · Severity (P0/P1/P2) · Consequence · Recommended solution · Dependencies · Priority/order.

**Severity scale:** P0 = blocks the "trustworthy native answer" claim now. P1 = materially degrades quality or integrity. P2 = correctness/consistency debt, no runtime answer impact.

---

## 0. Mission Update — 2026-12-07 (Four-Core Strengthening)

Re-verified against current source and runtime. Fixes below were targeted, tested and regression-covered by `packages/ai-core/tests/four_core/test_native_independence.py` (6/6 pass).

| ID | Status 2026-12-07 | Evidence / resolution |
|---|---|---|
| B1 | **OPEN** (measured) | 24-prompt matrix confirms incoherence/emptiness; 15-prompt conversation suite accepts 0/4 cores and multi-turn retention is 0/6; requires training (out of scope) |
| B2 | **FIXED** | `production/current.json` → run3 checkpoint, `parameters: 8973632`; pointer test passes |
| B3 | **FIXED** | `model_id` honored at router + HTTP; resource fallback and legacy load can no longer replace a requested model |
| B4 | **FIXED** | `conversation_skill` no longer echoes; `central_brain` returns `NATIVE_GENERATION_FAILED`; `ai.ts` treats C7 `success:false`/empty as failure |
| B5 | **ROOT CAUSE IDENTIFIED · MITIGATED** | Training data defect measured: `data/core02_reasoning/train.jsonl` has 2,386 rows but only 944 unique user prompts and 250 unique answers; `1. Boil water. 2. Add tea leaves…` appears 150× and the literal unfilled placeholder `Yes, {a} studies.` appears 200×. Router now rejects the recipe leak at runtime. |
| B6 | **OPEN (root cause measured)** | Digits tokenize cleanly (`17` and `25` are single tokens), so tokenization is not the cause. `data/core03_math/train.jsonl` has 1,576 rows dominated by small-integer answers (462 unique); the 8.97M model learned answer-shaped numbers, not arithmetic. Requires training/tooling. |
| B7 | **OPEN (root cause measured)** | Medium logits: for English prompts the argmax next token is id 0 = PAD, so generation stops at step 1 (empty). Bengali prompts generate but loop. Model was trained 3 epochs on 1,449 raw Bangla docs with no chat format; English is OOD and pad dominates. Requires retraining; BOS does not change it. |
| B8 | **IMPLEMENTED · UNIT VERIFIED** | `_format_retrieval_context` added in `ml-service/main.py`; local search hits are prepended to the native-model prompt and traced as `retrieval_used` / `retrieval_results`. Verified against the local index (5 docs / 11 chunks; `AI` → 1 hit → 166-char context). Live end-to-end with retrieval NOT VERIFIED. |
| B9 | **IMPLEMENTED · MODELS FAIL** | `packages/ai-core/evaluation/quality_gate.py` runs a fixed 6-probe deterministic gate. All four cores currently FAIL (Core-01 empty 0.333; Core-02 template 1.0; Core-03/04 arithmetic + Bengali thresholds). Gate is for promotion/CI; it is not enforced as a hard block in live routing. |
| B10 | **MITIGATED** | Supersession banners on stale reports |
| B11 | **DOCUMENTED** | Unregistered artifacts listed; nothing deleted |
| B12 | **DOCUMENTED** | Zero-weight manifests inventoried |
| B13 | **DOCUMENTED** | Worker placeholders unchanged |
| B14 | **DOCUMENTED** | `AI_PROVIDER_*` confirmed unread by source |
| B15 | **OPEN** | Core-04 language metadata still broader than its corpus |

---

## P0 — Blocks the core mission claim

### B1 — Answer quality is not established

| Field | Content |
|---|---|
| Problem | No measured evidence that the native models produce correct, coherent conversational answers in bn/en/banglish. |
| Evidence | `packages/ai-core/eval_reports/neural_benchmark_20261115_163335.json`: `lang_match_rate 0.50`, `eos_rate 0.231`, `avg_repetition 0.091`; samples incoherent. 2026-12-07 conversation suite: 0/4 cores accepted (checks 2/11, 0/11, 0/11, 2/11); multi-turn 0/6 every core. |
| Root cause | 8.97M Core-01 was SFT-trained for too few steps on limited data; no language/coherence target was gated before routing it as the general fallback. |
| Affected component | Core-01 (fallback + C7 native model), `model_registry.py`, `model_router.py`, `central_brain.py`. |
| Severity | P0 |
| Consequence | The product's primary claim ("independent native AI brain") is unproven; users receive fluent-looking but wrong text. |
| Recommended solution | Complete Run4 SFT, then enforce an evaluation gate (exact/contains + language match + human spot-check) before a checkpoint becomes PRIMARY/FALLBACK. |
| Dependencies | B9 (eval gate in routing), B2 (correct pointer), training data pipeline. |
| Priority | 1 — gate for any "AI works" claim. |

### B2 — Production pointer mislabeled and silently redirected

| Field | Content |
|---|---|
| Problem | `production/current.json` advertises "Core-01-34M / 34,543,424 params" but points at the 8.97M SFT run2 checkpoint; the ML service silently redirects it to Core-01 Run3. |
| Evidence | `packages/ai-core/models/production/current.json`; `ml-service/main.py` L457–489 redirects any checkpoint with `transformer_blocks.` keys via `registry.load("nexus-core-01")`; measured params of the target are 8,973,632. |
| Root cause | Pointer/registry drift between training and serving; redirect added as a workaround instead of failing loudly. |
| Affected component | Production model pointer, `main.py` loader, deployment provenance. |
| Severity | P0 |
| Consequence | Any external audit of "which model is live" gets a false answer; capacity statements (34M) cannot be trusted. |
| Recommended solution | Correct the label to the actual artifact; remove the silent redirect or replace it with an explicit, logged mapping; add a startup check that pointer size == measured size. |
| Dependencies | B10 (unregistered checkpoints), evaluation gate B9. |
| Priority | 2 — before any capacity or scaling claim. |

### B3 — Per-request model selection is bypassed

| Field | Content |
|---|---|
| Problem | Requests that specify a model id (e.g. Core-01, Medium) are answered by Core-04 because routing ignores the id outside `/orchestrate`. |
| Evidence | `ml-service/test_individual_models.json`: Core-01 and Medium requests return Core-04 provenance; `model_router.py` collaborative path selects best-of-four regardless of requested `model_id`. |
| Root cause | `model_id` is accepted at the HTTP boundary but not threaded into `NexusBrain` decision logic. |
| Affected component | `ml-service/main.py`, `model_router.py` `generate()` entry points. |
| Severity | P0 |
| Consequence | Evaluation, benchmarking and specialist routing are unreliable; A/B and diagnosis of individual models is impossible through the public service. |
| Recommended solution | Honor `model_id` at every inference entry point; fail explicitly when the requested model is ineligible instead of substituting. |
| Dependencies | B5 (router eligibility), B9 (eval gate). |
| Priority | 3 — required before any per-model quality work is measurable. |

### B4 — Canned echo substitution in Stage C7

| Field | Content |
|---|---|
| Problem | When C7 native inference fails or returns empty, `conversation_skill` answers with `Received: <user message>` — a non-model canned string presented as an assistant reply. |
| Evidence | `packages/ai-core/skills/conversation_skill.py` L16–22; `central_brain/central_brain.py` L573–599 calls it after native inference fails. |
| Root cause | Failure path was made "graceful" with prose instead of an explicit error; no provenance flag marks the reply as non-neural. |
| Affected component | Stage C7 `CentralBrain`, conversation skill. |
| Severity | P0 |
| Consequence | It is impossible to claim "the native model is the only final answer generator" while this path can answer without a model. This is the single direct violation of the mission's independence requirement. |
| Recommended solution | Remove the echo; return a structured error/empty result and let the caller fall back to the ML service (which returns `NEURAL_MODEL` or an explicit failure), or route directly to ML. |
| Dependencies | None; smallest fix in the register. |
| Priority | 4 — cheap, high-integrity fix. |

---

## P1 — Materially degrades quality or integrity

### B5 — Core-02 template leakage while still router-eligible

| Field | Content |
|---|---|
| Problem | Core-02 reproducibly emits memorized boilerplate (e.g. `1. Boil water.`) yet remains enabled as a reasoning specialist. |
| Evidence | `data/core02_reasoning/train.jsonl`: 2,386 rows, 944 unique user prompts, 250 unique assistant answers; top answer `1. Boil water…` 150×; literal `Yes, {a} studies.` 200×; `verify_all_models.py` disables Core-02 after leakage; router now rejects the leak; runtime probe still reproduces it. |
| Root cause | Dataset duplication + unfilled template placeholders in the synthetic reasoning builder, not a runtime formatting bug. Two epochs on a collapsed answer distribution teach the model to emit the most frequent lines regardless of the question. |
| Affected component | Core-02, `model_router.py` specialist routing. |
| Severity | P1 |
| Consequence | Reasoning requests can receive confidently formatted but irrelevant templates. |
| Recommended solution | Single source of truth for model eligibility; router must read the verification result. |
| Dependencies | B9 (gate). |
| Priority | 5. |

### B6 — Core-03 math capability is weak

| Field | Content |
|---|---|
| Problem | The designated math specialist scores near zero on held-out arithmetic. |
| Evidence | `eval_reports/core03_sft_v2_eval.json`: exact 0.092, arithmetic bn/en near zero (87 records). Probe: `17 + 25` → `67.`; tokenizer maps `17` and `25` to single tokens (ids 2162, 1438), so digits are not fragmented. Training file `data/core03_math/train.jsonl`: 1,576 rows, 462 unique answers, dominated by small integers. |
| Root cause | Insufficient math SFT data/epochs for a 8.97M model; no chain-of-thought or tool-assisted arithmetic. |
| Affected component | Core-03, MATH specialist route. |
| Severity | P1 |
| Consequence | Math answers are unreliable; the "math specialist" label overstates capability. |
| Recommended solution | Do not market as math-capable until gated; add curated arithmetic data and/or a deterministic calculator tool in the answer path. |
| Dependencies | B1 training pipeline. |
| Priority | 6. |

### B7 — MediumTransformer produces empty generation

| Field | Content |
|---|---|
| Problem | The emergency fallback loads but returns empty/gibberish output. |
| Evidence | Logit probe: English prompts → argmax id 0 (PAD) at the first step → empty. Bengali prompts → repetitive Bangla. Training: 3 epochs, 1,449 raw Bangla documents, `max_len` 128, no chat format. Config d_model 128 · 2L · vocab 8000 = 2,468,928 params. BOS-prefixed prompt still stops at PAD. |
| Root cause | Under-trained, Bangla-only, raw-text model; English is out of distribution and PAD is the highest-probability continuation. Not a missing-BOS or loader bug. |
| Affected component | `nexus-medium`, router fallback chain. |
| Severity | P1 |
| Consequence | A last-resort fallback can silently produce nothing, surfacing as an error instead of an answer. |
| Recommended solution | Remove from eligible fallback set until retrained and gated; or keep as load-only diagnostic. |
| Dependencies | B9. |
| Priority | 7. |

### B8 — Retrieval computed but not wired into answers

| Field | Content |
|---|---|
| Problem | Search/RAG results are produced in `main.py` but were never passed to `brain.respond`, so knowledge claims were not grounded. |
| Evidence | Before fix: `ml-service/main.py` computed `search_results`, then called `brain.respond(message)`. After fix: `_format_retrieval_context` prepends up to 3 local hits (300 chars each) and the trace records `retrieval_used`, `retrieval_results`, `prompt`. Verified with the local index (5 docs / 11 chunks; query `AI` → 1 hit → 166-char context). |
| Root cause | Pipeline stages built independently; context injection never completed. Also the legacy formatter read a non-existent `snippet` key instead of `text`. |
| Affected component | `main.py` orchestration, knowledge path. |
| Severity | P1 |
| Consequence | Any "knowledge/RAG" capability claim is architecture-only, not runtime. Retrieval never authors the answer; it is prompt input only. |
| Recommended solution | Done at integration level. Remaining: live end-to-end test with an indexed corpus and a model that can use context (blocked by B1). |
| Dependencies | B1 eval. |
| Priority | 8. |

### B9 — No evaluation gate in the answer path

| Field | Content |
|---|---|
| Problem | No automated check prevents a regressed or ineligible checkpoint from serving answers. |
| Evidence | `evaluation/quality_gate.py` now runs 6 deterministic probes with explicit thresholds (empty ≤ 0.20, template ≤ 0.20, unique ≥ 0.50, arithmetic 42, Bengali script ≥ 0.50). Result `eval_reports/quality_gate_20261207.json`: **all four cores FAIL**. Routing still selects by static config + availability. |
| Root cause | Verification was an offline script, not part of promotion/routing. |
| Affected component | `model_registry.py`, `model_router.py`, promotion flow. |
| Severity | P1 |
| Consequence | Every other quality blocker can recur silently after any retrain. |
| Recommended solution | Gate exists; next step is to make it mandatory in promotion and decide (owner policy) whether live routing hard-blocks failing models. |
| Dependencies | B1, B5, B7. |
| Priority | 9 — the systemic fix. |

---

## P2 — Correctness / consistency debt (no runtime answer impact)

### B10 — Documentation drift on model capacity and view count

| Field | Content |
|---|---|
| Problem | Older reports state Medium ≈5.8M (d_model 256/6L/vocab 2000) and "16 views"; registry truth is 2,468,928 (d_model 128/2L/vocab 8000) and 22 views. |
| Evidence | `VISUAL_MASTER_ARCHITECTURE_QA_VALIDATION_REPORT.md` and `VISUAL_MASTER_ARCHITECTURE_FINAL_REPORT.md` pre-date the native audit; superseded by view 03/18 and this register. |
| Root cause | Reports written before checkpoints were measured; no supersession note added. |
| Affected component | `FINAL_REPORT/*` historical documents. |
| Severity | P2 |
| Consequence | Readers can cite wrong capacity numbers. |
| Recommended solution | Add a supersession banner to the stale reports pointing to `NATIVE_AI_AUDIT_REPORT.md`; keep originals unmodified otherwise. |
| Dependencies | None. |
| Priority | 10. |

### B11 — Unregistered checkpoints on disk

| Field | Content |
|---|---|
| Problem | SFT run2, multilingual (10 ckpts), quick, and medium epoch states exist but are absent from the registry. |
| Evidence | `NATIVE_AI_AUDIT_REPORT.md` §2.2; `model_registry.py` MODEL_DEFS has no entries for them. |
| Root cause | Training runs were saved without registry registration. |
| Affected component | Checkpoint storage vs registry. |
| Severity | P2 |
| Consequence | Ambiguous provenance; run2 is the mislabeled production target (B2). |
| Recommended solution | Register or explicitly archive each artifact with a status label; do not delete. |
| Dependencies | B2. |
| Priority | 11. |

### B12 — Zero-weight role manifests treated as models

| Field | Content |
|---|---|
| Problem | 18 `nexusai_*/model_manifest.json` entries declare `ARCHITECTURE_PREPARED` with capacity profiles but zero weights; several alias to Core-04. |
| Evidence | `NATIVE_AI_AUDIT_REPORT.md` §2.3; manifests contain no checkpoint path. |
| Root cause | Capability scaffolding was created ahead of trained artifacts. |
| Affected component | Role/domain registry, docs. |
| Severity | P2 |
| Consequence | Domain coverage can be misread as implemented. |
| Recommended solution | Mark manifests as `PLANNED` in any inventory surface; never count them as models. |
| Dependencies | None. |
| Priority | 12. |

### B13 — Worker handlers are placeholders

| Field | Content |
|---|---|
| Problem | Background worker handlers for several job types are stubs, not real implementations. |
| Evidence | `apps/worker` handler registrations return placeholder results; no model/DB side effects. |
| Root cause | Worker scaffolded for queue topology before job logic. |
| Affected component | `apps/worker`. |
| Severity | P2 |
| Consequence | Async job features are architecture-only. |
| Recommended solution | Document as prepared; implement per-feature when scoped. |
| Dependencies | None. |
| Priority | 13. |

### B14 — Dead environment variables

| Field | Content |
|---|---|
| Problem | `AI_PROVIDER_ALIAS`, `AI_PROVIDER_BASE_URL`, `AI_PROVIDER_API_KEY` are present in env files but read by no source file. |
| Evidence | `EXTERNAL_AI_DEPENDENCY_AUDIT.md` finding #1; grep shows only docs reference them. |
| Root cause | Leftover from an abandoned provider abstraction. |
| Affected component | `.env.example`, `.env`, `apps/web/.env.local`, docs. |
| Severity | P2 |
| Consequence | Suggests an external-provider dependency that does not exist; confuses audits. |
| Recommended solution | Remove from example env and docs (config cleanup, not runtime code) or annotate as unused. |
| Dependencies | None. |
| Priority | 14. |

### B15 — Core-04 language claim conflict

| Field | Content |
|---|---|
| Problem | Registry claims Core-04 serves en+bn, while its training config describes Bengali-only data (318 curated records). |
| Evidence | `NATIVE_AI_AUDIT_REPORT.md` §4 "Language claims"; `core04_sft_v3` training config vs registry metadata. |
| Root cause | Metadata written from intent, not from the actual corpus. |
| Affected component | Core-04 registry metadata, knowledge route. |
| Severity | P2 |
| Consequence | English knowledge answers may be outside the trained distribution. |
| Recommended solution | Align registry language metadata with corpus evidence; re-evaluate English before claiming it. |
| Dependencies | B1 eval. |
| Priority | 15. |

---

## Summary

| Severity | IDs | Count |
|---|---|---|
| P0 | B1, B2, B3, B4 | 4 |
| P1 | B5, B6, B7, B8, B9 | 5 |
| P2 | B10–B15 | 6 |
| **Total** | | **15** |

**Ownership:** B2/B3/B4 are fixed with regression tests; B5 root cause is identified and mitigated at runtime; B8 is implemented and unit-verified; B9 gate is implemented and all four cores currently fail it. B1/B6/B7 and B15 remain open and require training/data work (prohibited in this phase). B10–B14 are documented, not silently removed.

**Status legend:** register = VERIFIED (all entries traced to code/artifact evidence). Runtime state of `:8003`/`:8000` and production env = NOT VERIFIED.
