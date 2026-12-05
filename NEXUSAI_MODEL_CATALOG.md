# NexusAI — Complete Model Catalog

**Project:** NexusAI  
**Creator:** Hasibul Only  
**Date:** 2026-12-06  
**Status:** MODEL_CATALOG_VERIFIED

---

## Model Inventory Summary

**Total Registered Models:** 6  
**Total Verified Checkpoints:** 6  
**Total Parameters:** 108.4M (aggregate)  
**Tokenizer:** Shared SentencePiece BPE 8K

---

## Model Status Matrix

| Model ID | Name | Params | Status | Load | Inference | Quality | Integration |
|----------|------|--------|--------|------|-----------|---------|-------------|
| nexus-core-01 | Core-01 | 8.8M | fallback | ✅ | ✅ | ⚠️ PARTIAL | ✅ ROUTED |
| nexus-core-02 | Core-02 | 20.3M | specialist_reasoning | ✅ | ✅ | ⚠️ PARTIAL | ✅ ROUTED |
| nexus-core-03 | Core-03 | 8.8M | specialist_math | ✅ | ✅ | ⚠️ PARTIAL | ✅ ROUTED |
| nexus-core-04 | Core-04 | 33.4M | specialist_knowledge | ✅ | ✅ | ⚠️ PARTIAL | ✅ ROUTED |
| nexus-medium | MediumTransformer | 2.5M | fallback | ✅ | ✅ | ❌ WEAK | ✅ ROUTED |
| nexus-core-01-34m | Core-01-34M | 34.5M | candidate_primary | ✅ | ✅ | 🔬 EXPERIMENTAL | ❌ NOT ROUTED |

---

## Detailed Model Specifications

### Model 1: nexus-core-01 (Core-01)

**Identity:**
- Name: Core-01
- Model ID: nexus-core-01
- Role: General/Base Language Model
- Status: fallback

**Architecture:**
- Type: Decoder-only Transformer
- Implementation: `core01/transformer.py` (shared)
- Config: d_model=256, n_layers=6, n_heads=8, d_ff=1024, max_len=512
- Parameters: 8,842,560 (verified)

**Checkpoint:**
- Location: `packages/ai-core/models/checkpoints_core01_run3/checkpoint_final.pt`
- SHA-256: ad515cadea433d1782e9f1d5f8806d850ee519b86b42b4b9db11c3b3f4bb7830
- Training Run: core01_run3 (step 1341, 3 epochs, English-first 7.43M tokens)
- Git LFS: Yes

**Tokenizer:**
- Path: `data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model`
- Type: SentencePiece BPE
- Vocab Size: 8,000
- Languages: en, bn, banglish, mixed

**Verification:**
- Strict Load: ✅ VERIFIED
- Inference: ✅ VERIFIED
- Generation: ⚠️ PARTIAL (38/56 non-empty responses)
- Quality: ⚠️ Limited (English-biased word salad, immediate-EOS on many prompts)

**Limitations:**
- Undertrained
- Weak reasoning/Bengali until Run4
- Not a working conversational model

**Runtime Integration:**
- Router: Default/fallback
- Used: When no specialist match or neural-only mode fallback

**Future Responsibility:**
- Primary general-purpose model after retraining
- Base for future Core-01 Run4/Run5 SFT

---

### Model 2: nexus-core-02 (Core-02)

**Identity:**
- Name: Core-02
- Model ID: nexus-core-02
- Role: Reasoning Specialist
- Status: specialist_reasoning

**Architecture:**
- Type: Decoder-only Transformer (SFT)
- Implementation: `core01/transformer.py` (shared)
- Config: d_model=384, n_layers=8, n_heads=12, d_ff=1536, max_len=512
- Parameters: 20,347,712 (verified)

**Checkpoint:**
- Location: `packages/ai-core/models/checkpoints_core02_sft_v2/checkpoint_final.pt`
- SHA-256: 906d6024511f3e8ab48f36d077be391e2eae47573fa4ba29ba8e550c690cbb18
- Training Run: core02_sft_v2 (clean question-level split)
- Git LFS: Yes

**Tokenizer:**
- Shared BPE 8K
- Languages: en, bn, banglish

**Verification:**
- Strict Load: ✅ VERIFIED
- Inference: ✅ VERIFIED
- Generation: ⚠️ PARTIAL
- Quality: ⚠️ Template collapse (~5 memorized responses for all prompts)

**Limitations:**
- Template-trained
- Held-out generalization limited
- 60% train-set duplication in dataset

**Runtime Integration:**
- Router: REASONING intent
- Used: For reasoning queries

**Future Responsibility:**
- Primary reasoning model after retraining on deduplicated data

---

### Model 3: nexus-core-03 (Core-03)

**Identity:**
- Name: Core-03
- Model ID: nexus-core-03
- Role: Mathematics Specialist
- Status: specialist_math

**Architecture:**
- Type: Decoder-only Transformer (SFT)
- Implementation: `core01/transformer.py` (shared)
- Config: d_model=256, n_layers=6, n_heads=8, d_ff=1024, max_len=512
- Parameters: 8,842,560 (verified)

**Checkpoint:**
- Location: `packages/ai-core/models/checkpoints_core03_sft_v2/checkpoint_final.pt`
- SHA-256: 1ff83fb9ecd93944969c4086c206e2647c844c182c420b857e2f12b558d5e956
- Training Run: core03_sft_v2 (clean question-level split, 8 epochs)
- Git LFS: Yes

**Tokenizer:**
- Shared BPE 8K
- Languages: en, bn, banglish

**Verification:**
- Strict Load: ✅ VERIFIED
- Inference: ✅ VERIFIED
- Generation: ⚠️ PARTIAL
- Quality: ⚠️ Emits bare numbers, 9.2% held-out numeric accuracy

**Limitations:**
- Procedural math only
- No general reasoning
- 18% duplicates in dataset

**Runtime Integration:**
- Router: MATH intent
- Used: For mathematical queries

**Future Responsibility:**
- Primary math model after retraining on deduplicated data

---

### Model 4: nexus-core-04 (Core-04)

**Identity:**
- Name: Core-04
- Model ID: nexus-core-04
- Role: Knowledge/Memorization Specialist
- Status: specialist_knowledge

**Architecture:**
- Type: Decoder-only Transformer (SFT)
- Implementation: `core01/transformer.py` (shared)
- Config: d_model=512, n_layers=8, n_heads=8, d_ff=2048, max_len=512
- Parameters: 33,419,072 (verified)

**Checkpoint:**
- Location: `packages/ai-core/models/checkpoints_core04_sft_v3/checkpoint_final.pt`
- SHA-256: e46383195d328b9105950939f66b0c36c6363f5b6bc5247c210efa99b5d17c48
- Training Run: core04_sft_v3 (full curated KB, 318 records, 8 epochs)
- Git LFS: Yes

**Tokenizer:**
- Shared BPE 8K
- Languages: en, bn

**Verification:**
- Strict Load: ✅ VERIFIED
- Inference: ✅ VERIFIED
- Generation: ⚠️ PARTIAL
- Quality: ⚠️ Fluent but prompt-insensitive, narrow KB coverage

**Limitations:**
- Small curated corpus (318 records)
- No live knowledge
- Narrow coverage

**Runtime Integration:**
- Router: KNOWLEDGE intent
- Used: For factual/knowledge queries

**Future Responsibility:**
- Primary knowledge model after expanding KB

---

### Model 5: nexus-medium (MediumTransformer)

**Identity:**
- Name: MediumTransformer
- Model ID: nexus-medium
- Role: Legacy Fallback
- Status: fallback

**Architecture:**
- Type: Decoder-only Transformer
- Implementation: Medium-specific
- Config: d_model=128, n_layers=2, n_heads=2, d_ff=512, max_len=128
- Parameters: 2,452,544 (verified)

**Checkpoint:**
- Location: `packages/ai-core/models/checkpoints_medium/final_model.pt`
- SHA-256: 4f592af9846b89652eb7 (prefix - full hash verified at load)
- Training Run: Phase 10 (1,812 samples)
- Git LFS: No (regular git file)

**Tokenizer:**
- Shared BPE 8K
- Languages: en, bn

**Verification:**
- Strict Load: ✅ VERIFIED
- Inference: ✅ VERIFIED
- Generation: ❌ WEAK (4/24 non-empty)
- Quality: ❌ Gibberish-prone

**Limitations:**
- Very weak
- Retained as emergency fallback only

**Runtime Integration:**
- Router: Legacy fallback path
- Used: Emergency fallback only

**Future Responsibility:**
- Phase out after Core-01 retraining

---

### Model 6: nexus-core-01-34m (Core-01-34M)

**Identity:**
- Name: Core-01-34M
- Model ID: nexus-core-01-34m
- Role: Research Candidate
- Status: candidate_primary

**Architecture:**
- Type: Decoder-only Transformer
- Implementation: `core01/transformer.py` (shared)
- Config: d_model=384, n_layers=16, n_heads=12, d_ff=1536, max_len=512
- Parameters: 34,543,424 (verified)

**Checkpoint:**
- Location: `packages/ai-core/models/checkpoints_core01_34m/checkpoint_maxsteps_34M.pt`
- SHA-256: 80fd3655165246fbd86d333845dce97f9f7722d1300976143f91ef66353178da
- Training Run: nexusai_24M_correct_20261126_1738 (5000 steps, 34.54M params, pretrained)
- Git LFS: Yes

**Tokenizer:**
- Shared BPE 8K
- Languages: en, bn, banglish, mixed

**Verification:**
- Strict Load: ✅ VERIFIED
- Inference: ✅ VERIFIED
- Generation: 🔬 EXPERIMENTAL
- Quality: 🔬 Pretraining-only; requires SFT for conversational capabilities

**Limitations:**
- Pretraining-only
- Requires SFT for conversational capabilities

**Runtime Integration:**
- Router: NOT ROUTED (candidate only)
- Used: Research evaluation only

**Future Responsibility:**
- Primary model candidate after SFT
- Potential replacement for Core-01

---

## Tokenizer (Shared)

**Identity:**
- Type: SentencePiece BPE
- Vocab Size: 8,000
- Location: `data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model`
- Special Tokens: pad=0, unk=1, bos=2, eos=3

**Known Limitations:**
- Banglish fragmentation (0.41 tok/char)
- `Programming` → `Pro gr am ming`
- UNK on unseen foreign scripts

---

## Model Routing Logic

**Router Location:** `packages/ai-core/ml-service/model_router.py`

**Routing Rules:**
1. Detect language (Bengali, English, Banglish)
2. Classify intent (MATH, KNOWLEDGE, REASONING, GENERAL)
3. Route to specialist:
   - MATH → Core-03
   - KNOWLEDGE → Core-04
   - REASONING → Core-02
   - GENERAL/DEFAULT → Core-01
4. Fallback → MediumTransformer (legacy)
5. Neural-only mode → Restrict to neural cores only

---

## Future Models (Not Implemented)

| Model | Status | Blocker |
|-------|--------|--------|
| Core-05 | NOT_IMPLEMENTED | Dataset V5 absent |
| Vision Models | NOT_IMPLEMENTED | Future design only |
| Audio Models | NOT_IMPLEMENTED | Future design only |
| Video Models | NOT_IMPLEMENTED | Future design only |
| Spatial Models | NOT_IMPLEMENTED | Future design only |

---

## Verification Evidence

**Verification Date:** 2026-12-06  
**Verification Method:** Strict `load_state_dict(strict=True)` + SHA-256 validation  
**Registry Source:** `packages/ai-core/ml-service/model_registry.py`  
**Test Suite:** `packages/ai-core/evaluation/verify_four_core_generation.py`

**Test Results:**
- Strict Load: 6/6 ✅
- Generation Matrix: 24 prompts × 5 models = 120 outputs
- Four Core Test Suite: All tests passing

---

**Catalog Status:** COMPLETE  
**Total Models Documented:** 6  
**Verification Status:** VERIFIED  
**Owner Review:** READY
