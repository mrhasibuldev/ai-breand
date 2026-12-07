# NexusAI — Model and Dataset Checksum Verification

**Project:** NexusAI  
**Original Creator:** HASIBUL ONLY  
**Repository:** https://github.com/mrhasibuldev/ai-breand  
**Branch:** main  
**Verification Date:** 2026-12-06  
**Verification Status:** PARTIAL

---

## Executive Summary

Model checkpoints and GSM8K dataset are intact. Tokenizer SHA-256 does not match the expected historical value. Bongchat Arrow file is missing but recoverable from Hugging Face.

**Model Checkpoints:** INTACT ✅  
**Tokenizer SHA-256:** MISMATCH ⚠️  
**GSM8K Dataset:** INTACT ✅  
**Bongchat Dataset:** MISSING BUT RECOVERABLE ⚠️

---

## Model Checkpoints

### Checkpoints Medium

**Files:** 7 checkpoints  
**Status:** ALL INTACT ✅

1. checkpoint_epoch_1.pt - 56 MB ✅
2. checkpoint_epoch_2.pt - 56 MB ✅
3. checkpoint_epoch_3.pt - 56 MB ✅
4. checkpoint_epoch_4.pt - 56 MB ✅
5. checkpoint_epoch_5.pt - 56 MB ✅
6. final_model.pt - 29 MB ✅
7. best_model.pt - 29 MB ✅

**Total Size:** 333 MB ✅

---

## Tokenizer Verification

### File: packages/ai-core/tokenizer/tokenizer.py

**Current SHA-256:** 15e3fb0387ecdc5318f4e474a54de1d60b6964ca759f830f0c27211d86a8c58c  
**Expected SHA-256:** 2fcc6a87c9ded27d1f8ad6c2dc0ff747ca4dc52db68ffde9a6e229b2cd3d8052  
**Status:** MISMATCH ⚠️

**Analysis:** The tokenizer file has been modified since the expected historical checksum. This could be due to:
- Legitimate updates
- Whitespace changes
- Content modifications

**Recommendation:** Review tokenizer changes before production use.

---

## GSM8K Dataset

### Files

**Status:** INTACT ✅

1. packages/data/external/gsm8k/train/data-00000-of-00001.arrow - 3.8 MB ✅
2. packages/data/external/gsm8k/train/dataset_info.json ✅
3. packages/data/external/gsm8k/train/state.json ✅
4. packages/data/external/gsm8k/test/data-00000-of-00001.arrow - 0.7 MB ✅
5. packages/data/external/gsm8k/test/dataset_info.json ✅
6. packages/data/external/gsm8k/test/state.json ✅
7. packages/data/external/gsm8k/manifest.json ✅
8. packages/data/external/gsm8k/dataset_dict.json ✅

**Status:** GSM8K dataset fully intact ✅

---

## Bongchat Dataset

### Manifest and Metadata

**Status:** INTACT ✅

1. packages/data/external/bongchat/manifest.json ✅
2. packages/data/external/bongchat/dataset_dict.json ✅
3. packages/data/external/bongchat/train/dataset_info.json ✅
4. packages/data/external/bongchat/train/state.json ✅

### Arrow File

**Status:** MISSING FROM WORKING TREE ⚠️

**Expected File:** packages/data/external/bongchat/train/data-00000-of-00001.arrow  
**Expected Size:** ~274 MB  
**Current Status:** NOT PRESENT ❌

### Recovery Information

**Source:** Hugging Face - lumatic-ai/BongChat-v1-253k  
**License:** MIT  
**Repository:** https://huggingface.co/datasets/lumatic-ai/BongChat-v1-253k  
**License:** MIT  
**Revisions:** Multiple revisions available  

**Recovery Command:**
```bash
pip install huggingface_hub
huggingface-cli download lumatic-ai/BongChat-v1-253k --repo-type dataset --local-dir packages/data/external/bongchat
```

**Storage Required:** ~274 MB  
**Compatibility:** Compatible with existing loaders  

**Status:** RECOVERABLE FROM HUGGING FACE ✅

---

## Model Manifests

**Total Models:** 19 model manifests  
**Status:** ALL INTACT ✅

All model manifests in packages/ai-core/models/ are present and valid.

---

## Final Assessment

**Model Checkpoints:** INTACT ✅  
**Tokenizer SHA-256:** MISMATCH ⚠️  
**GSM8K Dataset:** INTACT ✅  
**Bongchat Dataset:** MISSING BUT RECOVERABLE ⚠️  
**Model Manifests:** INTACT ✅

---

**Original Creator:** HASIBUL ONLY  
**Project:** NexusAI - Independent Native AI Brain  
**Repository:** https://github.com/mrhasibuldev/ai-breand  
**Verification Status:** PARTIAL ⚠️
