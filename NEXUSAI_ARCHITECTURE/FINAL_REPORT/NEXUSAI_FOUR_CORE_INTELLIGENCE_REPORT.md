# Four-Core Current State Report

**Project:** NexusAI — Four-Core Native Intelligence  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Deliverable:** 1 (canonical)  
**Evidence sources:** registry/loader source, checkpoint measurement, runtime generation, acceptance benchmark (`eval_reports/four_core_acceptance_20261207.json`)

---

## 1. Ground Truth Table

| Field | Core-01 | Core-02 | Core-03 | Core-04 |
|---|---|---|---|---|
| Registry ID | `nexus-core-01` | `nexus-core-02` | `nexus-core-03` | `nexus-core-04` |
| Role (registry) | general fallback | reasoning specialist | math specialist | knowledge specialist / PRIMARY |
| Checkpoint | `checkpoints_core01_run3/checkpoint_final.pt` | `checkpoints_core02_sft_v2/checkpoint_final.pt` | `checkpoints_core03_sft_v2/checkpoint_final.pt` | `checkpoints_core04_sft_v3/checkpoint_final.pt` |
| SHA-256 | `ad515cad…` ✅ | `906d6024…` ✅ | `1ff83fb9…` ✅ | `e4638319…` ✅ |
| Size (bytes) | 106,777,501 | 82,229,073 | 35,934,577 | 134,776,913 |
| Architecture | core01 decoder, d256·6L·8H | SFT decoder, d384·8L·12H | SFT decoder, d256·6L·8H | SFT decoder, d512·8L·8H |
| Measured tensors | **8,973,632** | **20,544,320** | **8,973,632** | **33,681,216** |
| Strict-load params (config formula) | 8,842,560 | 20,347,712 | 8,842,560 | 33,419,072 |
| Tokenizer | shared BPE 8,000 | shared BPE 8,000 | shared BPE 8,000 | shared BPE 8,000 |
| Loads | YES | YES | YES | YES |
| Generates | YES (empty on 8/24 prompts) | YES | YES (numbers only) | YES |
| Actual behaviour | incoherent English fragments | memorized recipe template | 1–3 digit numbers for every input | memorized corpus sentences, often off-topic |
| Classification | **Partially Operational** | **Verified-generating / Weak quality** | **Verified-generating / Failed for its role** | **Verified-generating / Memorization-bound** |

The measured-vs-strict delta is exactly the positional embedding table (`d_model × max_len`): 131,072 / 196,608 / 262,144. No missing or unexpected state-dict keys.

## 2. Which Model Actually Answers

- **Manual selection:** verified at the router and HTTP layers. Requesting Core-01/02/03/04 returns provenance `model_id` equal to the requested id, with that checkpoint's SHA prefix.
- **Auto mode (`/orchestrate`, neural_only + `NEURAL_ONLY_CHAT`):** four-core collaborative generation; all four are attempted sequentially, then one response is chosen by the router's heuristic quality score. In the observed run, Core-04 won a factual question with an unrelated memorized English sentence.
- **Non-collaborative auto mode:** orchestrator suggests a model by intent; router specialist/primary path is used.
- **Stage C7 (`:8003`):** hardcodes `nexus-core-01` for conversation (`central_brain.py` L548).

## 3. Models Outside the Four-Core Set

| Model | Status | Note |
|---|---|---|
| `nexus-core-01-34m` | Verified load/generate, **not routed** | 34,740,032 params, pretraining-only, separate registry entry |
| `nexus-medium` | Partially operational | 2,468,928 params; 20/24 benchmark prompts returned empty; not a Core model |
| SFT run2 / multilingual / quick | Implemented, not runtime-verified | unregistered training artifacts; run2 was the old production pointer (fixed) |

## 4. 2026-12-07 Corrections Applied

1. **Production pointer** corrected from a mislabeled "Core-01-34M / 34.54M" pointing at an 8.97M run2 artifact to `checkpoints_core01_run3` with measured `parameters: 8973632`.
2. **C7 canned echo removed** — failed native inference now returns an explicit failure; the conversation skill no longer fabricates `Received: …`.
3. **User-selected model can no longer be silently replaced** by the resource fallback or production default.
4. **Template-leak output rejected** by the router (Core-02's `Boil water` recipe), aligning runtime with the offline verifier.

## 5. Verdict

All four cores are real, intact, locally loaded, and genuinely generate tokens. None of them currently demonstrates reliable instruction-following in Bengali, English, or Banglish. Core-04 is the only model producing fluent sentences, and those sentences are frequently memorized answers to different questions.

**Verified:** identity, checkpoint, tokenizer, load, token generation.  
**Not verified / failed:** conversational answer quality, instruction following, multi-turn retention for every core.  
**No training, checkpoint or tokenizer modification was performed.**

## 6. Expanded Verification (same day)

The 24-prompt matrix above is extended by a 15-prompt conversation suite + 3 dialogues per core and a 6-probe promotion gate. Results, with raw outputs:

| Evidence | Result |
|---|---|
| `NEXUSAI_CONVERSATION_QUALITY_REPORT.md` | 0/4 cores accepted; checks 2/11, 0/11, 0/11, 2/11; multi-turn 0/6 every core |
| `NEXUSAI_LANGUAGE_CAPABILITY_REPORT.md` | Only Core-04 writes Bengali (0.93); no core answers a Bengali question; Banglish not demonstrated |
| `quality_gate_20261207.json` | All four cores FAIL the 6-probe gate |
| `NEXUSAI_INFERENCE_OPTIMIZATION_REPORT.md` | CPU baseline: load ≤2.2 s, 0.20–2.51 s/turn; Core-04 slow due to long outputs without KV cache |
| `NEXUSAI_PATTERN_AND_TEMPLATE_AUDIT.md` | Core-02 dataset: 944 unique prompts / 250 answers, literal `{a}` placeholders; Core-03: 462 unique answers |
| `NEXUSAI_ENGINEERING_BLOCKER_REGISTER.md` | B5/B6/B7 root-caused; B8 retrieval implemented; B9 gate implemented |

No conclusion in §1–§5 is reversed by the expanded run; the failures are quantified rather than inferred.
