# NEXUSAI Conversation Quality Report

**Deliverable:** 3 (canonical)  
**Project:** NexusAI — Four-Core Native Intelligence  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Evidence:** `packages/ai-core/eval_reports/four_core_conversation_benchmark_20261207.json` (raw outputs for all runs)  
**Harness:** `packages/ai-core/evaluation/four_core_conversation_benchmark.py`

---

## 1. Method

Every core was loaded through `model_registry` and run on the same 15-prompt single-turn suite plus three scripted 3-turn dialogues. Decoding was fixed and deterministic:

```
do_sample=false · temperature=1.0 · top_k=1 · top_p=1.0
repetition_penalty=1.1 · max_new_tokens=32 · device=cpu
```

Serialization follows each model family's trained convention:

| Family | Prompt format | Why |
|---|---|---|
| Core-01 (run3) | `[BOS] + raw prompt` (runtime uses raw prompt; checkpoint is `PRETRAINING_COMPLETED`) | No SFT chat tags were trained into this checkpoint |
| Core-02/03/04 (SFT v2/v3) | `[BOS] user: … EOS assistant: … EOS …` | Matches `core01/sft_dataset.py` |

Mechanical checks are explicit and narrow (exact word, 42 present, `def ` present, three fruit words, name present, ≥60 characters). They are **not** semantic quality scores. A long but irrelevant answer can pass `explain_len`; this is stated wherever it occurs.

**Deterministic decoding makes identical repeated outputs expected.** Sameness alone is not treated as evidence of a canned response.

---

## 2. Single-Turn Results

| Core | Empty | Unique outputs / 15 | Mechanical checks passed | Avg latency |
|---|---|---|---|---|
| Core-01 | 2 (`convo_en`, `math_en`) | 14 | 2 / 11 | 0.42 s |
| Core-02 | 0 | 7 | 0 / 11 | 0.58 s |
| Core-03 | 0 | 9 | 0 / 11 | 0.20 s |
| Core-04 | 0 | 13 | 2 / 11 | 2.51 s |

The two "passes" for Core-01 and Core-04 are both the `explain_len` rule (output ≥ 60 chars); the content is unrelated to the question. No core passed instruction-following, unseen knowledge, arithmetic, list generation, code, or name-recall checks.

### Observed behaviour by core

| Core | What it actually does | Representative output |
|---|---|---|
| Core-01 | Continues pretraining-style text; math-dataset contamination (`<<10+3=15>>`, `####`) | `The first person is a total of 10 + 3 = <<10+3=15>>15 #### 6` |
| Core-02 | Collapses to the most frequent training templates | `1. Boil water.` / `No, that is a contradiction.` |
| Core-03 | Emits answer-shaped integers | `78.` / `210.` / `23.` |
| Core-04 | Retrieves a memorized Bengali/English fact, often off-question | Asked `What is 17 + 25?` → `The ocean covers most of Earth's surface…` |

Core-04 is the only core that consistently produces fluent full sentences, and its Bengali outputs are grammatical. It is still not answering the question: it reproduces facts from its 318-record training set.

---

## 3. Multi-Turn Results

Three dialogues (EN name recall, BN color recall, Banglish fruit recall), three turns each.

| Core | Checked turns passed | Observed |
|---|---|---|
| Core-01 | 0 / 6 | Context not used; repeated turns often empty |
| Core-02 | 0 / 6 | Recipe/contradiction templates; no name/color/fruit recall |
| Core-03 | 0 / 6 | Integers only |
| Core-04 | 0 / 6 | Fluent but unrelated memorized facts; `DNA হলো…` for a name question |

**Conclusion:** multi-turn context retention is not demonstrated by any core. The serialization is correct (assistant turns are included with EOS boundaries); the failure is model capability, not prompt assembly.

---

## 4. Conversation Acceptance Threshold

Proposed, explicit threshold for calling a core "conversation-capable":

1. Empty rate ≤ 0.10 on the 15-prompt suite.
2. Instruction-following checks ≥ 0.80 (including one exact-match instruction).
3. Unseen-question checks ≥ 0.60.
4. Multi-turn retention ≥ 0.80 over 6 checked turns.
5. No template output in ≥ 2 consecutive probes.
6. Human relevance review confirms answers address the prompt.

**Current result: 0 / 4 cores pass.** Core-04 passes only criterion 1 and partially 5.

---

## 5. Verdict

| Question | Answer |
|---|---|
| Do all four cores generate native tokens? | **YES — VERIFIED** |
| Are answers conversational and on-topic? | **NO — FAILED** |
| Is multi-turn context retained? | **NO — FAILED (0/6 checked turns each)** |
| Is this acceptable as a conversational AI? | **NO — NOT ACCEPTED** |

The conversation gap is a learned-capability gap. It cannot be closed by prompt formatting, routing, or decoding changes alone; it requires SFT data cleanup (Core-02), arithmetic data/tooling (Core-03), and broader instruction data (Core-01/04). Training was prohibited in this phase and was not performed.
