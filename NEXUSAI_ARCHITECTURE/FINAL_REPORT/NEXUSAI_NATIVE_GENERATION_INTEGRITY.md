# Native Inference Integrity Report

**Project:** NexusAI — Four-Core Native Intelligence  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Deliverable:** 2 (canonical)  
**Scope:** user message → tokenizer → selected core → token generation → decode → final response

---

## 1. Verified Call Chain

```
UI (ChatInterface.tsx:464 auth / :287 guest)
  → POST :4000/api/v1/ai/chat
  → apps/api/src/routes/ai.ts:109  Stage C7 /tasks (:8003)
      → stage_c7_api.py:203-248  CentralBrain.execute_plan
      → central_brain.py:546-572 execute_native_inference("nexus-core-01", …)
      → native_model_loader.py:86-106 → core01/inference.py:52
  → on C7 failure/empty (ai.ts:122-137, corrected): POST :8000/orchestrate
      → main.py:1041-1256 → NexusBrain.respond (model_router.py:387-657)
      → registry.generate (model_registry.py:285-315)
      → torch.load local .pt + model.generate (CPU)
```

Both branches terminate in local PyTorch token generation. No HTTP client to any AI provider exists in either branch.

## 2. Step Evidence

| Step | Component | Evidence |
|---|---|---|
| Language detection | `model_router.py:19-41` | script/marker regex; no model substitution |
| Intent classification | `model_router.py:67-86` | rules only; used for routing, not answer text |
| Manual model selection | `model_router.py:428-438` | `model_id` bypasses collaboration; direct `_try_model` |
| Prompt construction | `model_router.py:422-426` | last 3 history messages concatenated (text only) |
| Tokenization | `core01/tokenizer_interface.py` | SentencePiece BPE 8k, pad 0 / unk 1 / bos 2 / eos 3 |
| Forward pass + generation | `model_registry.py:285-315` | `chat_generate` / `core01 .generate` / medium loop |
| EOS handling | each engine | Core-01/SFT stop on EOS; Medium stops on EOS or PAD |
| Decoding | tokenizer decode | model-produced ids only |
| Response guard | `main.py:1189-1215` | invalid output → empty response + `GENERATION_ERROR` |
| Provenance | `model_registry.py:305-314` | model id, checkpoint, SHA, tokenizer SHA, executed flag |

## 3. Runtime Identity Tests (2026-12-07)

### 3.1 In-process router (`brain.respond`, manual selection)

| Requested | `model_used` | Provenance model | SHA prefix | Neural executed | Output |
|---|---|---|---|---|---|
| nexus-core-01 | nexus-core-01 | nexus-core-01 | ad515cadea43 | true | incoherent English fragment |
| nexus-core-02 | nexus-core-02 | nexus-core-02 | 906d6024511f | true | `1. Boil water.` |
| nexus-core-03 | nexus-core-03 | nexus-core-03 | 1ff83fb9ecd9 | true | `15.` |
| nexus-core-04 | nexus-core-04 | nexus-core-04 | e46383195d32 | true | AI definition (fluent, correct for that one prompt) |

### 3.2 HTTP `/orchestrate` (FastAPI TestClient)

| Request | Response source | model_used | Output |
|---|---|---|---|
| `model_id=nexus-core-03`, “Calculate 12 + 30” | NEURAL_MODEL | nexus-core-03 | `49.` (wrong arithmetic, but that core answered) |
| `model_id=nexus-core-01`, same | NEURAL_MODEL | nexus-core-01 | math-like fragment ending `#### 15` |
| no model_id, factual question | NEURAL_MODEL | nexus-core-04 (collaborative) | memorized AI definition (irrelevant) |

No requested id was replaced by another model. The earlier audit's “Core-01/Medium answered by Core-04” observation was not reproducible against the current code.

## 4. Substitution Points — Current Status

| # | Location | Before | After 2026-12-07 |
|---|---|---|---|
| 1 | `conversation_skill.py:16-22` | returned `Received: <msg>` | returns empty + `status: failed`; **no canned text** |
| 2 | `central_brain.py` conversation branch | fell through to skill after native failure | returns `NATIVE_GENERATION_FAILED`, response `""` |
| 3 | `ai.ts` C7 handling | HTTP 200 with `success:false` was shown as answer | checks `success`/empty → explicit ML fallback |
| 4 | `main.py` resource fallback | could override user-selected model | override disabled when `model_id` given |
| 5 | `main.py` legacy load | unknown/failed requested model fell back to production | raises; no silent substitution |
| 6 | `model_router._try_model/_try_specialist` | any ≥3-char text accepted | template-leak text rejected |
| 7 | `model_router` explicit-model failure | returned error (already correct) | unchanged; regression-tested |
| 8 | C7→ML fallback | silent to user | still automatic but logged; both are local models |
| 9 | `safety_guard` output rejection | empty + error | unchanged |
| 10 | UI HTTP error path | canned Bengali apology | unchanged (error path only, not an answer substitute) |

Remaining non-model text: safety refusals and empty-error messages. They are not presented as model answers.

## 5. Limits of Verification

- **NOT VERIFIED:** live `:8003` service with database permission seeds, because no local services were running during this audit. C7 branch was verified by source + unit-level skill test, not an end-to-end HTTP run.
- **NOT VERIFIED:** production `.env` and any deployment-time URL override.
- **VERIFIED:** both repo branches load local checkpoints only; no external inference client.

## 6. Verdict

Native generation path: **VERIFIED** for the ML service (in-process + HTTP), **PARTIALLY VERIFIED** for Stage C7 (source-verified, runtime service unavailable). Silent canned substitution: **REMOVED**. Remaining caveats are service/deployment state, not repository behaviour.
