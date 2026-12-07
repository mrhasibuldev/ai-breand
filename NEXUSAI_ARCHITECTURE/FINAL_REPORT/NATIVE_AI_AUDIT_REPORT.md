# Native AI Model Inventory & Answer-Pipeline Analysis

**Project:** NexusAI — Independent Native AI Brain  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Covers deliverables:** 3 (Verified Native AI Model Inventory), 5 (Native Answer Generation Pipeline Analysis)

**Method:** repository inspection; read-only parameter count via `torch.load(map_location="meta", mmap=True)`; SHA-256 verification; existing evaluation artifacts. No checkpoint, tokenizer, model config or runtime was modified.

---

## 1. Source of Truth

- **Registry and loader:** `packages/ai-core/ml-service/model_registry.py` — `MODEL_DEFS` (L19–146), `validate()` (L172–192), `load()` (L194–228), `generate()` (L285–315).
- **Runtime router:** `packages/ai-core/ml-service/model_router.py` — `NexusBrain`; PRIMARY `nexus-core-04`, FALLBACK `nexus-core-01`, specialists for MATH/REASONING/KNOWLEDGE, four-core collaborative mode.
- **Secondary path:** `packages/ai-core/central_brain/native_model_loader.py` — reuses the registry but implements only `loader="core01"`; used by Stage C7 with a hardcoded `nexus-core-01`.
- **Production pointer:** `packages/ai-core/models/production/current.json`.

---

## 2. Verified Model Inventory

All six registered checkpoints were independently measured and hash-checked on 2026-12-07.

| Model ID | Name / role | Architecture | Measured params | Checkpoint | SHA-256 (prefix) | Status |
|---|---|---|---|---|---|---|
| `nexus-core-04` | Core-04 · knowledge · primary | `core_decoder_only_transformer_sft`, d_model 512 · 8L · 8H · max_len 512 · vocab 8000 | **33,681,216** | `models/checkpoints_core04_sft_v3/checkpoint_final.pt` (134,776,913 B) | `e4638319…` ✅ | Operational & Verified (mechanical); narrow 318-record corpus |
| `nexus-core-01` | Core-01 · general · fallback | `core01_decoder_only_transformer`, d_model 256 · 6L · 8H · max_len 512 · vocab 8000 | **8,973,632** | `models/checkpoints_core01_run3/checkpoint_final.pt` (106,777,501 B) | `ad515cad…` ✅ | Partially Operational; load/generate verified, quality weak |
| `nexus-core-02` | Core-02 · reasoning specialist | SFT decoder, d_model 384 · 8L · 12H · max_len 512 · vocab 8000 | **20,544,320** | `models/checkpoints_core02_sft_v2/checkpoint_final.pt` (82,229,073 B) | `906d6024…` ✅ | Partially Operational; reproducible template leakage |
| `nexus-core-03` | Core-03 · math specialist | SFT decoder, d_model 256 · 6L · 8H · max_len 512 · vocab 8000 | **8,973,632** | `models/checkpoints_core03_sft_v2/checkpoint_final.pt` (35,934,577 B) | `1ff83fb9…` ✅ | Partially Operational; held-out math exact 0.092 |
| `nexus-core-01-34m` | Core-01-34M · research candidate | Core-01 class, d_model 384 · 16L · 12H · max_len 512 · vocab 8000 | **34,740,032** | `models/checkpoints_core01_34m/checkpoint_maxsteps_34M.pt` (415,656,259 B) | `80fd3655…` ✅ | Loads/generates; pretraining-only; **not routed** |
| `nexus-medium` | MediumTransformer · emergency fallback | `medium_transformer`, d_model 128 · 2L · 2H · d_ff 512 · max_len 128 · vocab 8000 | **2,468,928** | `models/checkpoints_medium/final_model.pt` (29,539,569 B) | `4f592af9…` ✅ | Partially Operational; loads, empty/gibberish output |

Registry `expected_params` values are slightly lower than measured because positional-embedding parameters are excluded from the config formula (e.g. Core-01 8,842,560 expected vs 8,973,632 measured).

### 2.1 Shared tokenizer

All six use `data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model`: SentencePiece BPE, **8,000 pieces** (`.vocab` = 8,000 lines), pad 0 / unk 1 / bos 2 / eos 3. `core01/tokenizer_interface.py::create_default_tokenizer` (L203–220) hard-fails on vocab mismatch. SFT cores use textual `user:` / `assistant:` turn markers, not special tokens.

### 2.2 Artifacts present but not registered

| Artifact | Contents | Status |
|---|---|---|
| `checkpoints_core01_sft_run2/` | 2 × 106.8 MB step-1 SFT checkpoints | Implemented but Not Runtime Verified; **is the `production/current.json` target** despite a 34.54M label |
| `checkpoints_core01_sft_multilingual/` | 10 checkpoints (~106.8 MB each) | Implemented but Not Runtime Verified |
| `checkpoints_core01_sft_quick/` | 1 checkpoint (35.9 MB) | Implemented but Not Runtime Verified |
| `checkpoints_medium/checkpoint_epoch_1..5` | 5 × 57.9 MB training states with optimizer | Training artifacts, not routed |
| `checkpoints/` | 5 × ~2.2 MB legacy SmallTransformer (vocab 597) | Excluded by registry (tokenizer incompatible) |
| Empty dirs: `checkpoints_core02_sft_v3`, `core03_sft_v3`, `core04_sft_v4`, `checkpoints_retrained`, `checkpoints_sft_colab_run1` (`.placeholder`) | no weights | Missing required artifacts |

### 2.3 Role manifests, interfaces and aliases (not models)

- **18 `nexusai_*/model_manifest.json`** (bn, code, vision, audio, math, reasoning, research, science, memory, decision, creative, en, image, interaction, robotics, spatial, video, agent): `status: ARCHITECTURE_PREPARED`, capacity profiles only, zero weights; several map to `nexus-core-04`.
- **`nexusai_agent`, `nexusai_memory`**: software frameworks, not models.
- **`nexusai_core_01..04`**: config-only packages; weights live in `checkpoints_core*`.
- **`models/core_01..core_04`**: do not exist.
- **TypeScript `model-registry`, `model-router`, `model-adapter`**: interface scaffolding; `local-adapter.ts` L79–80 returns deterministic canned strings.
- **`nexusai_core_01_medium/config/model_config.py`**: planned 12L/512/32k vocab, no checkpoint (~41M estimate).

**Aliases:** `nexus-core-01` ≡ Core-01 Run3. `production/current.json` "Core-01-34M" is a mislabeled alias pointing at the 8.97M SFT run2 artifact; `ml-service/main.py` L457–489 silently redirects any checkpoint with `transformer_blocks.` keys to `registry.load("nexus-core-01")`.

### 2.4 Runtime status classification (per brief)

| Classification | Models |
|---|---|
| Operational and Verified | Core-04 (mechanical, narrow), Core-01-34M (mechanical, pretraining-only) |
| Partially Operational | Core-01, Core-02, Core-03, MediumTransformer |
| Implemented but Not Runtime Verified | SFT run2, multilingual, quick, legacy SmallTransformer |
| Registered but Missing Required Artifacts | empty v3/v4/retrained directories |
| Architecture Ready Only | 18 domain manifests, TypeScript adapters, `core_01_medium` |
| Planned | scaling stages S2–S4 (view 21) |

No claim is made that any model can generate quality Bengali, English, Banglish, code or mathematical answers. Existing evidence shows the opposite for several models (see §4).

---

## 3. Real Answer-Generation Pipeline

### 3.1 Verified call chain

1. **UI:** `apps/web/app/components/ChatInterface.tsx:464` (authenticated) / `:287` (guest) → `POST http://localhost:4000/api/v1/ai/chat`.
2. **API route:** `apps/api/src/routes/ai.ts:57-60` → signed `POST ${PYTHON_API_URL}/tasks` (default `http://localhost:8003`) at `:109-120`.
3. **Stage C7:** `packages/ai-core/api/stage_c7_api.py:203-248` → `CentralBrain.execute_plan` → `central_brain/central_brain.py:509-572`.
4. **C7 native inference:** `execute_native_inference("nexus-core-01", message, 64)` → `central_brain/native_model_loader.py:86-106` → `core01/inference.py:52` → local `torch.load` + `model.generate`.
5. **Fallbacks:** on C7 non-OK/exception (`ai.ts:127-134`) or guest UUID failure (`stage_c7_api.py:68`), the API calls `intelligenceEngine.respond` → `POST :8000/orchestrate` with `neural_only:true` (`intelligence-engine.ts:95-123`).
6. **ML service:** `ml-service/main.py:1041` → `NexusBrain` (`model_router.py:387-657`) → four-core collaborative generation → best-response selection → output validation (`main.py:1196-1245`).
7. **Final token generation:** `model_registry.py:285-315` (Core SFTs via `nexus_core.py:113-131`; Core-01 via `core01/inference.py`; Medium via inner loop).
8. **Persistence:** `inference_provenance` recorded; `messages` persisted by the memory service.

**Canonical visual:** view 19. **Sequence:** view 17.

### 3.2 Fallback and substitution points

| # | Location | Behavior | Active? |
|---|---|---|---|
| 1 | `ai.ts:127-134` | C7 failure → ML service (same local models) | Yes; always for guests |
| 2 | `central_brain.py:518-538` | "Permission denied: skill not authorized" returned as answer | Possible; depends on unseeded permission table |
| 3 | `central_brain.py:573-599` + `conversation_skill.py:16-22` | Canned `Received: <message>` echo | **Yes** when C7 native inference fails/empty |
| 4 | `central_brain.py:782-794` | "No model available for capability: conversation" | Possible if skill registry absent |
| 5 | `model_router.py:617-626` | Deterministic calculator string | Only when collaboration off / explicit model id |
| 6 | `model_router.py:168-186` | Primary → fallback local model | Non-collaborative path |
| 7 | `model_router.py:610-614, 652-657` | Empty response + error, no canned prose | Yes |
| 8 | `main.py:1095-1111` | Canned safety refusal | **Inactive** in neural-only mode |
| 9 | `main.py:1196-1213` | Invalid neural output → empty response + error | Yes |
| 10 | `intelligence-engine.ts:153` | `'No response from AI'` | When ML returns empty |
| 11 | `public-api.ts:170` | `'No response generated'` | Public API endpoint |
| 12 | `ChatInterface.tsx:361-384, 527-545` | Canned Bengali apology on HTTP error | Error path only |
| 13 | `main.py:1258-1879` | Greetings/identity/RAG/canned dicts | **Dead code** (unreachable after L1260) |
| 14 | `main.py:1159-1172` | Search/RAG computed but never passed to `brain.respond` | No effect on answers |

### 3.3 Is the native model required?

- **ML-service path:** effectively yes. With `NEURAL_ONLY_CHAT=true` and `neural_only:true`, successful answers are `NEURAL_MODEL`; failures return empty/error, not canned prose.
- **Stage C7 path:** **no**. A failed 64-token Core-01 call silently degrades to the canned `Received: …` echo. This is a real substitution of model output and is recorded as blocker B4.

No external provider can substitute on either branch (see external audit).

---

## 4. Capability Evidence (existing artifacts only)

| Evidence | Result |
|---|---|
| `eval_reports/neural_benchmark_20261115_163335.json` (Core-01 Run3, 13 prompts, CPU) | `lang_match_rate 0.50`, `eos_rate 0.231`, `avg_repetition 0.091`; sample answers incoherent (e.g. capital-of-Bangladesh prompt yields unrelated text) |
| `eval_reports/core02_sft_v2_eval.json` (132 records) | exact 0.742 / contains 0.848 overall, but `verify_all_models.py` records reproducible template leakage (`1. Boil water.`); disabled there, still enabled in router |
| `eval_reports/core03_sft_v2_eval.json` (87 records) | exact 0.092; arithmetic bn/en near zero |
| `eval_reports/core04_sft_v3_seen_eval.json` / `unseen_eval.json` | seen 0.733 / unseen 0.645 exact (30/31 items) on a 318-record curated corpus |
| `ml-service/test_individual_models.json` | Requests for Core-01 and Medium were answered by **Core-04**; per-request model selection is ignored outside `/orchestrate` |
| Runtime probe (read-only, 2026-12-07) | All six load; Core-01/Core-02/Core-03/Core-04 generate non-empty text; Medium produces empty output; Core-02 reproduces template leakage |

**Language claims:** tokenizer supports bn/en/banglish. Core-02 eval covers en/bn/banglish; Core-03 covers bn/banglish/en; Core-04 training config states Bengali-only data while the registry claims en+bn — unresolved (B15).

---

## 5. Verdict

- **VERIFIED:** six registered model artifacts, measured sizes, SHA-256 integrity, shared tokenizer, checkpoint locations, local-only inference implementation.
- **VERIFIED:** the C7-first / ML-fallback answer path and the canned C7 echo substitution.
- **VERIFIED:** no external inference provider participates in the answer path (separate audit).
- **NOT VERIFIED:** production runtime state (`:8003` service running, actual `.env`), database permission seeds, and generation quality beyond existing artifacts.
- **FAILED (quality gate):** conversational answers are not yet trustworthy; this is recorded as P0 blocker B1, not hidden.

**No model training, checkpoint, tokenizer or runtime change was performed.**
