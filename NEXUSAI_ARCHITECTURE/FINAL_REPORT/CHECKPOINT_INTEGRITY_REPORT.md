# Checkpoint Integrity Report

**Project:** NexusAI — Four-Core Native Intelligence  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Deliverable:** D  
**Method:** read-only SHA-256, meta-tensor parameter count, registry validation, strict state-dict load. No checkpoint was written, moved or converted.

---

## 1. Four-Core Checkpoints

| Model | Path (under `packages/ai-core/models/`) | SHA-256 | Registry match | Bytes | Last modified |
|---|---|---|---|---|---|
| Core-01 | `checkpoints_core01_run3/checkpoint_final.pt` | `ad515cadea433d1782e9f1d5f8806d850ee519b86b42b4b9db11c3b3f4bb7830` | ✅ | 106,777,501 | 2026-11-16 22:44 |
| Core-02 | `checkpoints_core02_sft_v2/checkpoint_final.pt` | `906d6024511f3e8ab48f36d077be391e2eae47573fa4ba29ba8e550c690cbb18` | ✅ | 82,229,073 | 2026-11-18 17:36 |
| Core-03 | `checkpoints_core03_sft_v2/checkpoint_final.pt` | `1ff83fb9ecd93944969c4086c206e2647c844c182c420b857e2f12b558d5e956` | ✅ | 35,934,577 | 2026-11-18 17:42 |
| Core-04 | `checkpoints_core04_sft_v3/checkpoint_final.pt` | `e46383195d328b9105950939f66b0c36c6363f5b6bc5247c210efa99b5d17c48` | ✅ | 134,776,913 | 2026-11-18 17:55 |

Additional registry artifacts: `nexus-core-01-34m` (`checkpoint_maxsteps_34M.pt`, 415,656,259 B, sha `80fd3655…` ✅) and `nexus-medium` (`final_model.pt`, 29,539,569 B, sha `4f592af9…` ✅).

## 2. Parameter Counts

| Model | Config (layers·d_model·heads) | Config-formula params | Measured tensors | Delta = positional table |
|---|---|---|---|---|
| Core-01 | 6 · 256 · 8 | 8,842,560 | 8,973,632 | 131,072 = 256×512 |
| Core-02 | 8 · 384 · 12 | 20,347,712 | 20,544,320 | 196,608 = 384×512 |
| Core-03 | 6 · 256 · 8 | 8,842,560 | 8,973,632 | 131,072 |
| Core-04 | 8 · 512 · 8 | 33,419,072 | 33,681,216 | 262,144 = 512×512 |
| Core-01-34M | 16 · 384 · 12 | 34,543,424 | 34,740,032 | 196,608 |
| Medium | 2 · 128 · 2 | 2,452,544 | 2,468,928 | 16,384 = 128×128 |

`expected_params` excludes the learned positional embedding; measured counts include it. Deltas are exact, so there is no shape mismatch.

## 3. Compatibility Checks

| Check | Result |
|---|---|
| File exists | ✅ all six |
| SHA-256 equals registry | ✅ all six |
| Strict state-dict load | ✅ all four cores, 0 missing / 0 unexpected keys |
| Tokenizer exists | ✅ `sp_bpe_8k.model` |
| Tokenizer SHA-256 | `2fcc6a87c9ded27d1f8ad6c2dc0ff747ca4dc52db68ffde9a6e229b2cd3d8052` |
| Tokenizer vocab | 8,000 pieces; pad 0 / unk 1 / bos 2 / eos 3 |
| Load + generate | ✅ four cores; Medium loads but 20/24 outputs empty |

## 4. Pointer Correction (B2)

`models/production/current.json` previously declared `Core-01-34M`, `parameters: 34543424`, pointing at `checkpoints_core01_sft_run2/test_checkpoint_v2.pt_final.pt` (an 8.97M step-1 artifact). Corrected on 2026-12-07 to:

- `checkpoint_path: checkpoints_core01_run3/checkpoint_final.pt`
- `parameters: 8973632`
- `model_name: Core-01`, `model_version: run3`
- note recording the previous mislabel

Regression test `tests/four_core/test_native_independence.py::test_production_pointer` asserts file existence and parameter match.

## 5. Artifacts Present but Not Registered

| Artifact | Contents | Decision |
|---|---|---|
| `checkpoints_core01_sft_run2/` | 2 × 106.8 MB step-1 SFT checkpoints | Former production target; not registered, not routed |
| `checkpoints_core01_sft_multilingual/` | 10 checkpoints | Not registered |
| `checkpoints_core01_sft_quick/` | 1 checkpoint | Not registered |
| `checkpoints_medium/checkpoint_epoch_1..5` | training states with optimizer | Training artifacts |
| `checkpoints/` | legacy SmallTransformer, vocab 597 | Excluded (tokenizer-incompatible) |
| empty v3/v4/retrained dirs | no weights | Missing artifacts, not models |

Nothing was deleted or moved.

## 6. Verdict

**VERIFIED:** identity, integrity, tokenizer compatibility, strict load, parameter truth for all four cores. The production pointer now matches the artifact it names. No checkpoint or tokenizer was modified.
