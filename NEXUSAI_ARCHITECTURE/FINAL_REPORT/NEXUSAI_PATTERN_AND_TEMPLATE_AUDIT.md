# Model Pattern & Template Audit

**Project:** NexusAI — Four-Core Native Intelligence  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Deliverable:** 5 (canonical)  
**Evidence:** `eval_reports/four_core_pattern_probe_20261207.json`, `eval_reports/four_core_acceptance_20261207.json`, `eval_reports/four_core_conversation_benchmark_20261207.json`, `eval_reports/quality_gate_20261207.json`, source trace

---

## 1. Method

- Six prompts per core under **fixed deterministic decoding** (`do_sample=false`, temperature 0, top_k 1, 32 new tokens): English capital question, Banglish paraphrase, Bengali paraphrase, exact repeat, arithmetic, unseen “Name three fruits”.
- 24-prompt multilingual generation matrix (greeting/conversation/knowledge/reasoning/math/follow-up × en/bn/banglish/mixed) under the same deterministic settings.
- Source trace of every path that can produce final text.

**Important:** deterministic decoding makes repeated identical outputs *expected*. Sameness alone is not evidence of a canned response. The findings below use source trace, cross-prompt behaviour, and output diversity together.

## 2. Findings

### Core-02 — template leakage (confirmed)

- 15 of 24 benchmark prompts returned recipe text (`1. Boil water.`, `2. Add tea leaves.`).
- Only 3 unique outputs across 6 probes; English/Bengali paraphrases of the same question produce the same recipe (similarity 0.60).
- The registry itself documents “template-trained”; the offline verifier disabled it for this reason.
- This is model-generated memorization, not a hardcoded answer: the ids come from the checkpoint's logits. It is still unusable as an answer.

**Dataset root cause (B5, measured):** `data/core02_reasoning/train.jsonl` has 2,386 rows but only **944 unique user prompts** and **250 unique assistant answers**. The answer `1. Boil water. 2. Add tea leaves…` occurs **150×**, and the literal unfilled template placeholder `Yes, {a} studies.` occurs **200×**. Two epochs over this collapsed answer distribution teach the model to emit the most frequent lines regardless of the question. The duplicate rate, not the runtime formatter, is the defect.

**Expanded benchmark confirmation:** in the 15-prompt conversation suite Core-02 produced only **7 unique outputs** (Core-01 14, Core-03 9, Core-04 13). The quality gate's template detector flagged **6/6 = 1.00** of its Core-02 probes as known templates.

### Core-04 — memorization, not canned code

- Outputs are fluent and diverse (5 unique in 6 probes), so it is not echoing a fixed string.
- However, the “capital of Bangladesh” prompt returned *“Artificial intelligence is the simulation of human intelligence…”* — a memorized corpus sentence tied to a different question. Bengali prompts returned unrelated factual sentences (e.g. a bridge description, renewable energy).
- In the 24-prompt run, English prompts produced English 4/6 and Bengali prompts produced Bengali 6/6, but relevance was frequently wrong.
- Conclusion: genuine generation from a memorization-bound 318-record corpus; not instruction-following.

### Core-01 — genuine but incoherent

- 8 of 24 benchmark outputs were empty; the rest are English fragments that do not answer the prompt (“The city is a country in the United States…”).
- Bengali prompts produced no Bengali script (0/6); one Bengali input produced an empty output.
- No template, no prompt echo beyond common function words.

### Core-03 — genuine but role-failed

- Every probe returned a bare number (`78.`, `15.`, `12.`), including non-math questions. 0/6 English prompts produced letters.
- This is consistent with its math-SFT objective but unusable for conversation; arithmetic accuracy is also low (see benchmark report).
- Dataset evidence: `data/core03_math/train.jsonl` has 1,576 rows but only **462 unique answers**, dominated by small integers; the model learned answer-shaped numbers, not arithmetic. Tokenization is not the cause — `17` and `25` are single tokens.

## 3. Echo / Repetition / Canned Checks

| Check | Result |
|---|---|
| Input echoed verbatim | No. The only overlap is common words (“is”, “the”, “of”) |
| Same output for different prompts | Core-02: yes (template). Core-04: no (5/6 unique). Core-01/03: varied |
| Repetition within output | Low (avg 0.00–0.16); Medium shows phrase loops |
| Hardcoded dictionary lookup | None found in the conversational path |
| Canned conversation skill | Removed 2026-12-07 (`conversation_skill.py` returns empty + failure) |
| C7 `Received: …` echo | Removed; C7 now returns explicit failure |
| Post-processing rewrites answer | No; safety guard may blank invalid output, never rewrite it |
| Tokens from model logits | Yes — provenance `neural_generation_executed=true`, model-specific outputs, strict checkpoint load |

## 4. Verdict

| Model | Pattern status | Evidence class |
|---|---|---|
| Core-01 | No canned pattern; incoherent generation | Verified (mechanical) |
| Core-02 | Training-template leakage | Verified (reproducible) |
| Core-03 | No template; numeric-only collapse | Verified |
| Core-04 | Memorized QA corpus, off-question retrieval | Verified |

No hidden canned substitution remains in the audited paths. The failures are **model-quality** failures, not software fakery.
