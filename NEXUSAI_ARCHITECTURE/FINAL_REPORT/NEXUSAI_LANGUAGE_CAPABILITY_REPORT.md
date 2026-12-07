# NEXUSAI Language Capability Report

**Deliverable:** 4 (canonical)  
**Project:** NexusAI — Four-Core Native Intelligence  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Evidence:** `packages/ai-core/eval_reports/four_core_conversation_benchmark_20261207.json`; `four_core_pattern_probe_20261207.json`; `four_core_acceptance_20261207.json`

---

## 1. Method

Language is measured by output script, not by intent. For every output:
- `bn_ratio` = Bengali Unicode letters / all letters.
- Banglish and mixed prompts are checked for whether the model stays in the user's language register (Romanized Bengali or code-switched), recorded qualitatively.
- Empty outputs are reported separately; they are not silently counted as language failures.

The suite has 8 EN, 5 BN, 1 Banglish and 1 mixed single-turn prompts per core, plus one Banglish and one Bengali multi-turn dialogue. Banglish/mixed sample sizes are small and are labelled as such.

---

## 2. Bengali

| Core | BN prompts | Empty | Avg `bn_ratio` | Bengali-script answers | Notes |
|---|---|---|---|---|---|
| Core-01 | 5 | 0 | 0.00 | 0 / 5 | Always English; math contamination |
| Core-02 | 5 | 0 | 0.16 | 0 / 5 | Fragments of Banglish/English; recipe templates |
| Core-03 | 5 | 0 | 0.00 | 0 / 5 | Integers only |
| Core-04 | 5 | 0 | **0.93** | **5 / 5** | Fluent Bengali, but memorized facts; often off-question |

Only Core-04 produces Bengali script. Its Bengali is grammatical and complete (e.g. a sentence about renewable energy or DNA), but the content is not conditioned on the question. **Bengali generation capability exists; Bengali conversational answering does not.**

A Bengali capital question (`বাংলাদেশের রাজধানী কোন শহর?`) is answered by no core with the capital. Core-01 returns empty in the 24-prompt matrix; Core-04 returns an unrelated fact.

---

## 3. English

| Core | EN prompts | Empty | Bengali-script leakage | Notes |
|---|---|---|---|---|
| Core-01 | 8 | 2 | 0 | English fragments; math/code contamination |
| Core-02 | 8 | 0 | 0.20 | Template English |
| Core-03 | 8 | 0 | 0 | Integers |
| Core-04 | 8 | 0 | 0.53 | Answers English prompts in Bengali about half the time |

Core-04's language selection is not user-following: an English question can receive a Bengali fact. That violates the "answer in the user's language" expectation even though the Bengali itself is well formed.

---

## 4. Banglish / Mixed

| Core | Banglish behaviour | Mixed behaviour |
|---|---|---|
| Core-01 | English continuation, no Romanized Bengali | English/math continuation |
| Core-02 | Fragments (`Hyan, though in reality porashona kore.`) inside templates | Same |
| Core-03 | Integers | Integers |
| Core-04 | Bengali script (not Romanized); off-topic | Bengali script; off-topic |

No core demonstrates controlled Banglish generation. Banglish is treated as a low-resource register in the data (252 rows in Core-02's reasoning set, 25 rows in the sft_v2 set) and is not represented as a reliable capability.

Paraphrase consistency from the pattern probe:
- Core-01: EN↔BN 0.000, EN↔Banglish 0.335
- Core-02: 0.596 / 0.333 (template collapse)
- Core-03: 0.333 / 0.286
- Core-04: 0.151 / 0.119 (different memorized facts per language)

None of these similarities indicates genuine cross-lingual understanding; high values track repeated templates, low values track unrelated memorized outputs.

---

## 5. Language Verdict

| Capability | Status | Evidence |
|---|---|---|
| Bengali script generation | **PARTIALLY VERIFIED** (Core-04 only) | 5/5 Bengali prompts produce Bengali script, 0.93 ratio |
| Bengali conversational answering | **FAILED** | 0/4 cores answer a Bengali question correctly |
| English generation | **PARTIALLY VERIFIED** | Fluent English from Core-04/02, but relevance fails |
| English instruction following | **FAILED** | 0/4 pass exact-word or list instructions |
| Banglish generation | **NOT DEMONSTRATED** | No controlled Romanized Bengali output |
| Mixed-language following | **NOT DEMONSTRATED** | Language choice not driven by the user's input |
| Automatic language matching | **FAILED** | Core-04 answers 53% of English prompts in Bengali |

**Not accepted as multilingual conversational capability.** The only real language asset is Core-04's Bengali fluency, which needs instruction tuning and grounding before it can be called conversational.
