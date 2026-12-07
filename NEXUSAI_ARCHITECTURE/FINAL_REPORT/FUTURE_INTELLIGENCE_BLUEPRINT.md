# Future Intelligence Blueprint — Model Capacity, Scaling & Independent AI Brain

**Project:** NexusAI — Independent Native AI Brain  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Covers deliverables:** 6 (Model Capacity & Scaling Blueprint), 7 (Independent AI Brain Architecture)

**Constraint:** This is design and planning only. No model training, checkpoint, tokenizer, database or runtime change was made. Parameter bands and hardware figures are planning estimates grounded in the measured baseline; they are not commitments or verified requirements.

**Measured baseline (2026-12-07):** six registered models, 2,468,928 – 34,740,032 parameters; shared 8k SentencePiece BPE; CPU inference; Core-01 benchmark `lang_match 0.50`, `EOS 0.231`; Core-03 math exact 0.092; Core-04 unseen exact 0.645 on a 318-record corpus.

---

## 1. Stage Model (view 21)

| Stage | Parameters | Core work | Hardware envelope (estimate) | Exit capability |
|---|---|---|---|---|
| S0 Baseline | 2.47M – 34.74M | current artifacts | CPU, 60 MB – 1.4 GB RAM | narrow, under-trained |
| S1 Hardening | unchanged | Run4 SFT, routing/production fixes, eval gate, remove canned echo | CPU | coherent short answers, honest failure |
| S2 Scale | 100–150M | 32k tokenizer, instruction data, memory context | 24–32 GB GPU | multi-turn coherence |
| S3 Scale | 300–500M | 64k tokenizer, bn/banglish corpus, reasoning/coding data | 40–80 GB GPU | reasoning, coding |
| S4 Frontier | 1B–3B+ | multi-GPU, multimodal adapters, continual learning | multi-GPU cluster | native multi-core + multimodal |

Why these bands: the measured 2.47M–34.74M models already span 60 MB–1.4 GB RAM at CPU inference; 100M+ is the next band that can plausibly learn instruction-following with a 32k vocabulary without an unrealistic data/hardware jump. Bands above 500M are explicitly conditional on confirmed GPU access and a much larger curated corpus. **No target parameter count is asserted as a requirement.** The owner decides whether to fund each stage.

---

## 2. Capability-by-Capability Plan

| # | Capability | Current limitation & cause | Required architecture change | Data / training | Hardware | Expected improvement | Main risk | Success measure |
|---|---|---|---|---|---|---|---|---|
| 1 | Parameter scaling | 2.47M–34.74M; undertrained | Registry promotion gates; staged checkpoints | Scale corpus with model | S2+: GPU | broader generalization | overfitting small corpus | held-out loss/exact |
| 2 | Deeper architectures | 2–16 layers; small d_model | Config-driven depth/width; checkpoint compatibility | matched tokenizer/data | GPU | reasoning depth | architecture/tokenizer drift | benchmark suite |
| 3 | Tokenization | 8k BPE; multilingual tokenizer JSON is 74 words (legacy) | 32k/64k BPE; versioned tokenizer registry | bn/en/banglish corpus | CPU for training prep | fewer tokens, better Banglish | checkpoint incompatibility | fertility, round-trip |
| 4 | Bengali/Banglish generation | Core-01 weak; benchmark shows poor Bengali | Balanced bn/banglish instruction data; language-tagged eval | curated native corpus | GPU for SFT | fluent bn/banglish | data scarcity/quality | human + lang-match eval |
| 5 | English generation | Core-04 narrow; Core-01 weak | Instruction tuning; deduplicated English corpus | curated English data | GPU | coherent English | corpus bias | exact/contains, human |
| 6 | Multi-turn conversation | Context assembly exists; model path uses single prompt; no proven history conditioning | Pass structured history to model; train on multi-turn dialogs | multi-turn conversations | S2 GPU | context retention | context leakage | turn-consistency eval |
| 7 | Native reasoning | Core-02 template leakage; weak generalization | Reasoning SFT + chain-of-thought data; eval gate | reasoning traces | S2/S3 GPU | multi-step reasoning | template overfit | held-out reasoning set |
| 8 | Mathematical intelligence | Core-03 exact 0.092 | Tool-augmented arithmetic with model explanation; math SFT | verified math pairs | S3 GPU | reliable arithmetic | model/tool attribution | exact-match, tool trace |
| 9 | Coding intelligence | no code-trained core | Code corpus + syntax eval; sandboxed execution | permissive code data | S3 GPU | code generation | license/security | unit-test pass rate |
| 10 | Decision-making | no dedicated capability | Decision SFT + uncertainty calibration | decision scenarios | S3 | better alternatives | hallucinated certainty | calibration/error |
| 11 | Creative generation | no dedicated capability | Creative SFT; sampling policy | creative corpora | S2/S3 | richer text | repetition/degeneration | human rating |
| 12 | Memory integration | 4/10 memory types; retrieval context now injected into the prompt (B8), grounding unproven | Context builder → model prompt; memory write/read lifecycle | memory interaction logs | CPU/S2 | personalized continuity | privacy/leakage | memory recall tests |
| 13 | Knowledge integration | retrieval computed but unused; Core-04 318 records | Retrieval-augmented prompt with citation; model remains answer generator | knowledge base + citations | CPU/S2 | factual coverage | retrieval mistaken as reasoning | citation accuracy |
| 14 | Multi-core collaboration | 4-core code exists; selection bypass and weak models | Router honors model id; quality-weighted selection; disabled-model list | eval per core | CPU | best-of-core answers | weakest model dominates | per-core routing tests |
| 15 | Agent orchestration | 8 agents/25 skills registered, not in chat path | Agents supply tools/context; model remains final generator | agent traces | CPU | task execution | agent answers bypass model | trace/provenance checks |
| 16 | Multimodal expansion | design only (legacy) | Encoder adapters + projection into core; multimodal memory | image/audio/video data | S4 GPU | multimodal understanding | scope explosion | modality benchmarks |
| 17 | Checkpoint upgrades | pointer mislabel; unregistered artifacts | Versioned promotion pipeline + rollback | versioned manifests | CPU | safe upgrades | silent regression | promotion gate |
| 18 | Evaluation & quality | no eval gate in answer path; weak baselines | Gate every promotion with language/exact/safety/latency tests | benchmark suites | CPU/GPU | measurable quality | benchmark overfit | published thresholds |

Dependencies across all rows: curated data, a stable tokenizer version, evaluation harness, and owner-approved hardware. Each stage must be preceded by a baseline measurement and followed by a published comparison; otherwise the change is not accepted.

---

## 3. Independent AI Brain Architecture (view 05 + 19)

### 3.1 Principle

The native model is the **only** component allowed to generate the final conversational answer. Memory, retrieval, tools, agents, databases and APIs may supply context, facts, calculations or actions; they may not silently become the answer generator. This is the architectural meaning of "independent native AI brain."

### 3.2 Layer model

| Layer | Current state | Future design |
|---|---|---|
| Control (Layer A) | Central Brain executes plans; C7 conversation path | Same, with explicit model-required contract and error propagation |
| Cognitive modules (Layer B) | Designed B-01…B-12; not all live | Reasoning, planning, evaluation, uncertainty modules around the core |
| Native cores | Six local checkpoints; four-core collaboration | Versioned cores with quality gates and specialist routing |
| Memory | 4/10 types; write/read lifecycle partial | Retention/privacy lifecycle, retrieval into prompt, memory evaluation |
| Knowledge | Ingestion partial; retrieval unused | Retrieval-augmented context with citations, never the answer itself |
| Tools/skills | 25 registered, 15 handlers; not in chat path | Tool outputs as structured context; model composes final answer |
| Agents | 8 registered; not in chat path | Agents orchestrate tools and sub-tasks; model remains final generator |
| Learning/evaluation | Offline training + eval artifacts | Promotion gate, regression suite, rollback, continual-learning lifecycle |

### 3.3 Error detection and quality improvement

1. **Runtime:** output sanity gate (empty/degenerate/validation), explicit `GENERATION_ERROR`, no canned substitution in the ML path; C7 echo removed 2026-12-07 (B4).
2. **Offline:** language match, exact/contains, safety, latency, repetition; per-core and held-out sets.
3. **Promotion:** no checkpoint becomes primary without a recorded evaluation and SHA-256; production pointer and label must agree (B2).
4. **Rollback:** previous verified checkpoint remains registered.

### 3.4 Current vs future (no flattening)

- **Current (2026-12-08):** local models generate; quality is weak (0/4 conversation accepted, gate fails all four); model selection is honored; C7 returns an explicit failure instead of an echo; retrieval context is injected into the prompt (live grounding unverified).
- **Designed:** S1 hardening makes the current architecture honest and measurable before any scaling.
- **Future:** S2–S4 scale parameters, data and modalities only after S1 gates pass.

---

## 4. Verdict

- **VERIFIED:** baseline measurement, hardware footprint and capability gaps.
- **NOT VERIFIED:** any future stage's expected capability; stages are hypotheses with explicit exit criteria.
- **BLOCKED:** training of any stage until data, evaluation and hardware are approved.
- **No training, checkpoint, tokenizer or runtime change was performed.**
