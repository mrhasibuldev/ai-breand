# Four-Core Scaling Blueprint

**Project:** NexusAI — Four-Core Native Intelligence  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Deliverable:** 7 (canonical)  
**Constraint:** design only. No training, no architecture change, no checkpoint conversion in this phase.

---

## 1. Baseline

| Model | Measured params | Architecture | Inference RAM (observed) | Latency (CPU, 48 tok) |
|---|---|---|---|---|
| Core-01 | 8,973,632 | d256 · 6L · 8H · ff1024 · ctx512 | ~420 MB | ~0.6 s |
| Core-02 | 20,544,320 | d384 · 8L · 12H · ff1536 · ctx512 | ~900 MB | ~0.5 s |
| Core-03 | 8,973,632 | d256 · 6L · 8H · ff1024 · ctx512 | ~420 MB | ~0.15 s |
| Core-04 | 33,681,216 | d512 · 8L · 8H · ff2048 · ctx512 | ~1.4 GB | ~1.3 s |
| Core-01-34M (candidate) | 34,740,032 | d384 · 16L · 12H · ff1536 · ctx512 | ~900 MB | not routed |

All use the shared 8,000-piece SentencePiece BPE. CPU-first deployment; fp32 weights.

## 2. Scaling Stages

| Stage | Target | Models affected | Purpose |
|---|---|---|---|
| S0 | current (2.47M–34.7M) | all | baseline integrity + evaluation |
| S1 | same weights, engineering hardening | all | fix routing/eval gates, Run4 SFT for Core-01 |
| S2 | 100–150M class | Core-01 (general), Core-04 (knowledge) | coherent multilingual conversation |
| S3 | 300–500M class | Core-02 (reasoning), Core-04 | multi-step reasoning, broader knowledge |
| S4 | 1B–3B+ class | one generalist or MoE | only if S3 data/eval justify it |

A 10× parameter increase multiplies memory and compute roughly 10× at fp32. CPU-only serving at 300M+ becomes latency-bound; GPU or quantized inference must be planned with the model, not after.

## 3. Per-Model Plan

### Core-01 — general conversational fallback (8.97M → 100–150M)

| Item | Plan |
|---|---|
| Current limitation | undertrained, empty/incoherent outputs, no Bengali |
| Recommended future architecture | d768–1024 · 12–16L · 12–16H · ctx 1024–2048 |
| Params / memory | 100–150M / 0.4–0.6 GB fp32 weights, 1.5–2.5 GB runtime |
| Training | Run4 SFT on balanced bn/en/banglish instruction data; 3–5 epochs |
| Checkpoint compatibility | new arch version; old checkpoints preserved |
| Migration | new registry id `nexus-core-01-v2`; A/B against Run3 |
| Risks | data quality, catastrophic forgetting, CPU latency |
| Validation | language match ≥0.8, EOS correctness, human spot-check |

### Core-02 — reasoning specialist (20.5M → 300–500M)

| Item | Plan |
|---|---|
| Current limitation | recipe-template leakage; no held-out reasoning |
| Future architecture | d1024 · 16–24L · 16H · ctx 2048 |
| Params / memory | 300–500M / 1.2–2 GB weights, 4–8 GB runtime |
| Training | de-duplicated reasoning traces, contrastive negatives, template-breaking augmentation |
| Migration | separate versioned checkpoint; verifier gate mandatory |
| Risks | memorization recurrence, compute cost |
| Validation | held-out reasoning set, template-leak detector must stay clean |

### Core-03 — math specialist (8.97M → 50–100M + tool use)

| Item | Plan |
|---|---|
| Current limitation | emits bare numbers; exact 0.092 |
| Future architecture | d512–768 · 10–12L · 8–12H · ctx 1024 |
| Params / memory | 50–100M / 0.2–0.4 GB weights |
| Training | step-by-step arithmetic data + answer format; deterministic calculator remains the source of truth |
| Migration | keep tool path; model explains, tool computes |
| Risks | hallucinated arithmetic; never accept a numeric answer without the calculator check |
| Validation | numeric oracle on held-out set; format compliance |

### Core-04 — knowledge specialist (33.7M → 100–150M + retrieval grounding)

| Item | Plan |
|---|---|
| Current limitation | 318-record memorization corpus; off-question retrieval |
| Future architecture | d768–1024 · 12–16L · ctx 2048 |
| Params / memory | 100–150M / 0.4–0.6 GB weights |
| Training | grounded QA with retrieved context, citation-style answers, negative samples |
| Migration | versioned checkpoint; keep corpus provenance |
| Risks | corpus licensing, hallucination, stale knowledge |
| Validation | answer relevance with retrieval on/off; off-corpus probe set |

## 4. Cross-Cutting Engineering

- **Tokenizer:** keep 8k BPE for v2; a larger vocab requires a new tokenizer and full retrain — do not mix.
- **Quantization:** int8/4-bit can cut memory 2–4×; validate output parity before enabling.
- **KV cache:** required beyond 1k context; measure per-model.
- **Serving:** CPU is adequate through S2 for single-user; S3+ needs GPU or batched quantized serving.
- **Registry:** every new checkpoint gets an id, SHA, config, expected params, and eligibility status. Old checkpoints are never overwritten.
- **Evaluation gate:** no scaled model enters PRIMARY/FALLBACK without passing the same matrix used here plus human review.

## 5. What Requires Training

Everything that changes learned behaviour: fixing Core-01 incoherence, Core-02 template leakage, Core-03 arithmetic, Core-04 relevance. Without training, this phase can only fix routing, provenance, canned substitution, and measurement — which it did.

## 6. Verdict

The blueprint is measured and staged. No model was trained, converted, or replaced. S2 is the first stage that plausibly supports trustworthy conversation; S3/S4 should not be attempted until S2 data and evaluation are healthy.
