# NexusAI GPU Training Package (Colab Free)

Prepared for the user's legitimate free-GPU session. NO training has been run — this is a ready-to-execute package.

## Contents to upload to Colab
- `packages/ai-core/core01/` (training.py, pretraining_driver.py, dataset.py, sft_dataset.py, tokenizer_interface.py, evaluation.py, inference.py)
- `packages/ai-core/models/checkpoints_core01_run3/checkpoint_final.pt` (baseline, ~102MB)
- `packages/ai-core/data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model`
- `packages/ai-core/data/unified_conversational/v5/{train,validation,test}.jsonl`
- `packages/ai-core/data/synthetic/banglish/out/banglish_sft_test.jsonl` (optional, small)
- `packages/ai-core/data/eval/conversational_eval_v2.jsonl` (held-out — NEVER train on it)

## Pre-flight (run in Colab first cell)
```python
import torch, os, shutil
print(torch.__version__, torch.cuda.is_available())
if torch.cuda.is_available():
    print(torch.cuda.get_device_name(0), torch.cuda.get_device_properties(0).total_memory/1e9, "GB VRAM")
print(shutil.disk_usage('/').free/1e9, "GB disk free")
# HARD GATE: require cuda + >=10GB free disk, else STOP
```

## Training entry point
`packages/ai-core/core01/pretraining_driver.py` — supports resume via checkpoint's `resume_state` (model+optimizer+scheduler+scaler+RNG). Verify `--help` after upload; use versioned output dir e.g. `checkpoints_sft_v1/`.

## Rules
- Batch size by measured VRAM (T4=16GB → bs 8-16 w/ AMP; L4=24GB → bs 16-32).
- Save checkpoint every N steps; keep last-known-good.
- After training: verify sha256, load checkpoint, run inference smoke test, then eval v2 vs baseline.
- Never train on `eval/` or `unified_conversational/v5/test.jsonl`.
- Licenses: verify per-source before including raw corpora; synthetic banglish is safe.

## Blockers before training
1. Licenses UNVERIFIED for raw corpora — use only verified/synthetic for first run.
2. Conversational SFT data ~7MB — small; augment with reviewed templates.
3. Confirm Colab GPU actually assigned (T4 typical; not guaranteed).
