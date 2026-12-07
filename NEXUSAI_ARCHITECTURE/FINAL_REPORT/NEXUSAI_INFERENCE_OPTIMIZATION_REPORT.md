# NEXUSAI Inference Optimization Report

**Deliverable:** 6 (canonical)  
**Project:** NexusAI — Four-Core Native Intelligence  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Constraint:** no training, no checkpoint modification, no tokenizer change. All figures are measured; no optimization below was applied to weights.

---

## 1. Measured Baseline (CPU, deterministic decoding)

Source: `packages/ai-core/eval_reports/four_core_conversation_benchmark_20261207.json` — 15 single-turn prompts + 3 dialogues per core, `max_new_tokens=32`, `do_sample=false`, `top_k=1`, `repetition_penalty=1.1`.

| Core | Params (measured tensors) | Load (cold) | Avg latency / turn | Min / max | RSS after run |
|---|---|---|---|---|---|
| Core-01 | 8,973,632 | 1.16 s | 0.42 s | 0.017 / 0.712 s | 270.5 MB |
| Core-02 | 20,544,320 | 2.16 s | 0.58 s | 0.220 / 1.544 s | 360.5 MB |
| Core-03 | 8,973,632 | 0.69 s | 0.20 s | 0.106 / 0.677 s | 403.1 MB |
| Core-04 | 33,681,216 | 2.17 s | **2.51 s** | 0.434 / 5.628 s | 556.6 MB |

All four models fit comfortably in memory and load in under 2.2 s on this CPU. Capacity is not the constraint; decode length and the absence of a KV cache are.

*Param counting note:* values above are tensor totals from the checkpoint (including the positional table). The config-formula counts are 8,842,560 / 20,347,712 / 8,842,560 / 33,419,072; the delta is the positional embedding table. This is documented in `NEXUSAI_FOUR_CORE_INTELLIGENCE_REPORT.md` §1.

## 2. Why Core-04 Is ~12× Slower Than Core-03

Core-04 is the largest model (33.68M tensors, d512 · 8L) and the only core that reliably emits full sentences. Three factors compound:

1. **Larger per-token compute.** 33.68M vs 8.97M (Core-03) and 20.54M (Core-02); d_model 512 vs 256/384.
2. **Longer outputs.** Core-02/03 stop after a template line or an integer; Core-04 generates full Bengali sentences, so it runs many more forward passes. Latency scales with `max_new_tokens`, and Core-04 is the only core that uses its budget.
3. **No KV cache.** The generation loop in `core01/inference.py` / the SFT decode path re-runs the full sequence through all layers at each step, so cost is O(n²) in generated length. This affects every core but only Core-04 generates long enough for it to dominate.
4. **Single-threaded CPU.** No `torch.set_num_threads` tuning or intra-op parallelism is configured; batch 1 is latency-bound, not throughput-bound.

Verify quickly: if Core-04 is capped at `max_new_tokens=16`, its average should fall roughly in proportion. It is not a model defect — it is decode-length cost.

---

## 3. What Is Already Right

- **Engine caching.** `ModelRegistry.load()` stores the built engine in `m["engine"]` and returns it on subsequent calls (model_registry.py L198–199). No reload per request.
- **Validation is cheap.** SHA-256 is computed once at load; `validate()` only stats files on later calls. No weights are re-hashed per request.
- **No hidden substitution cost.** After the B3 fix, a requested `model_id` is honoured; there is no fallback inference run that doubles latency.
- **Strict load.** `load_checkpoint_strict` prevents accidental architecture drift; it costs nothing at inference.

---

## 4. Safe Optimization Options (not yet applied)

Ordered by value per risk. None change weights, tokenizer, or training data.

| Option | Expected effect | Risk | Status |
|---|---|---|---|
| Cap `max_new_tokens` per route (e.g. 32 chat, 16 classification) | Proportional latency cut, especially Core-04 | Low | Proposed |
| Add KV cache to the decode loop | ~2–4× fewer FLOPs at long outputs | Medium; must not change outputs at temp 0 (verify) | Proposed |
| Set `torch.set_num_threads` to physical cores | 10–30% on CPU | Low | Proposed |
| Batch identical prompts in the eval harness only | Faster benchmarking, no product change | None | Proposed |
| Warm all four engines at startup | Removes first-request load spike (≤2.2 s) | Low; +~0.6 GB RSS | Proposed |
| `torch.inference_mode()` around generation | Small memory/speed gain | Low | Proposed |
| Weight quantization (int8) | 2× memory, faster matmul | **Changes numerics**; needs re-validation and new artifact | Not recommended in this phase |

The first five are configuration-level and can be regression-tested against the deterministic benchmark (same outputs expected at temperature 0, except where a KV-cache bug would alter them — that is the test).

---

## 5. Constraint Check

- No checkpoint was modified. SHA-256 hashes in `model_registry.py` still validate.
- No tokenizer was retrained or replaced.
- No training run was started.
- No deployment or infrastructure change was made.
- Latency numbers are from this machine; they are **NOT VERIFIED** as production figures.

---

## 6. Verdict

Inference is functional and memory-safe at the current scale. Core-04's latency is the expected consequence of its larger architecture (33.68M), long sentence outputs and the absence of a KV cache; memory footprint is not the constraint. The highest-value, lowest-risk next step is a KV-cache implementation plus per-route token caps, validated by re-running the deterministic benchmark and proving byte-identical outputs.
