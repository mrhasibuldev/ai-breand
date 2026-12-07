# Model Quality Benchmark Report

**Project:** NexusAI — Four-Core Native Intelligence  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Deliverable:** E  
**Raw data:** `packages/ai-core/eval_reports/four_core_acceptance_20261207.json` (24 prompts/model), `four_core_pattern_probe_20261207.json` (6 probes/model)  
**Settings:** CPU, `do_sample=false`, temperature 0, top_k 1, top_p 1.0, repetition_penalty 1.1, max 48 new tokens (32 in probe)

---

## 1. Method

One shared matrix of 24 prompts across greeting, conversation, knowledge, reasoning, math, and follow-up categories in English, Bengali, Banglish and mixed input. Every model receives identical prompts and decoding settings. Raw outputs are archived; no score is invented.

Scoring is mechanical: empty rate, template rate, script presence, repetition, latency. Semantic correctness is reported from spot inspection, not auto-claimed.

## 2. Mechanical Results

| Model | Load | Empty | Template | Avg latency | Avg chars | Repetition | Bengali-script on bn prompts | English-script on en prompts |
|---|---|---|---|---|---|---|---|---|
| Core-01 | ✅ | **8/24** | 0 | 0.58 s | 85 | 0.16 | 0/6 | 4/6 |
| Core-02 | ✅ | 0/24 | **15/24** | 0.49 s | 23 | 0.00 | 0/6 | 6/6 |
| Core-03 | ✅ | 0/24 | 0 | 0.15 s | 3 | 0.00 | 0/6 (numbers) | 0/6 (numbers) |
| Core-04 | ✅ | 0/24 | 0 | 1.32 s | 57 | 0.01 | 6/6 | 4/6 |
| Medium (not a core) | ✅ | 20/24 | 0 | 0.03 s | 15 | 0.07 | 4/6 | 0/6 |

## 3. Sample Raw Outputs (deterministic)

| Prompt | Core-01 | Core-02 | Core-03 | Core-04 |
|---|---|---|---|---|
| What is the capital of Bangladesh? | “The city is a country in the United States…” | “1. Boil water.” | “78.” | “Artificial intelligence is the simulation of human intelligence…” |
| বাংলাদেশের রাজধানী কোন শহর? | *(empty)* | “1. Boil water. 2. Add tea leaves.” | “23.” | unrelated Bengali sentence about a bridge |
| Name three fruits. | “The number of marbles are girls in the class…” | “1. Boil water.” | “12.” | (memorized corpus sentence) |
| What is 17 + 25? | *(empty)* | “1. Boil water.” | “67.” (wrong) | (memorized corpus sentence) |

## 4. Capability Classification

Status vocabulary per mission: Verified · Partially Verified · Weak · Failed · Not Tested.

| Capability | Core-01 | Core-02 | Core-03 | Core-04 |
|---|---|---|---|---|
| Loads / tokenizes / generates | Verified | Verified | Verified | Verified |
| Bengali output | Failed (0/6 script) | Failed (0/6) | Failed | Partially Verified (script present, relevance poor) |
| English output | Weak (incoherent) | Failed (template) | Failed (numbers) | Weak (fluent, often off-question) |
| Banglish handling | Failed | Failed | Failed | Weak |
| Instruction following | Failed | Failed | Failed | Failed |
| Response relevance | Failed | Failed | Failed | Failed |
| Repetition control | Partially Verified | Partially Verified (same template) | Partially Verified | Partially Verified |
| Multi-turn retention | Not Tested | Not Tested | Not Tested | Not Tested |
| Math | Failed (empty) | Failed | Weak (existing eval exact 0.092) | Failed |
| General knowledge | Failed | Failed | Failed | Weak (memorized corpus only) |

## 5. Existing Evaluation Cross-Check

| Artifact | Result | Consistent with today? |
|---|---|---|
| `neural_benchmark_20261115_163335.json` (Core-01) | lang_match 0.50, EOS 0.231, incoherent samples | Yes |
| `core02_sft_v2_eval.json` (132 records) | exact 0.742 / contains 0.848, but template leakage reproduced | Yes — benchmark scores came from a narrow format; runtime template dominates |
| `core03_sft_v2_eval.json` (87 records) | exact 0.092 | Yes — numeric-only collapse |
| `core04_sft_v3_seen/unseen` | seen 0.733 / unseen 0.645 on 318 curated records | Yes — high in-corpus, irrelevant out-of-corpus |

## 6. Interpretation

- Core-04 is the only model that produces fluent sentences, but it answers with memorized corpus text, not an inference about the user's question. Fluent output is not intelligence.
- Core-02's offline “0.742 exact” reflects a format it memorized (recipes/instructions), not reasoning.
- Core-03 learned to emit numbers, not arithmetic.
- Core-01 is undertrained (empty outputs, fragments) and does not produce Bengali.

## 7. Verdict

| Model | Benchmark status |
|---|---|
| Core-01 | **Weak** (mechanical Verified, quality Failed) |
| Core-02 | **Weak** (template-leakage) |
| Core-03 | **Failed for conversational role** |
| Core-04 | **Partially Verified** (fluent but memorization-bound) |

No model passes a conversational-quality gate today. The blocker remains **B1**; the only honest remedy is training (out of scope) plus a promotion gate.
