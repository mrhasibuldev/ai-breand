# NexusAI Four-Core Capability Forensic Audit

**Date:** 2026-11-20
**Audit Type:** READ-ONLY Forensic Investigation
**Auditor:** Devin (AI Coding Agent)
**Status:** COMPLETE

---

## Executive Summary

NexusAI currently has four Core models (Core 1, Core 2, Core 3, Core 4). This audit investigates their actual architectures, capabilities, training status, and suitability for supporting a Live Voice system.

**Critical Finding:** None of the four Cores have speech recognition, voice generation, or audio processing capabilities. All four are text-only Transformer language models.

**Architecture Reality:** All four Cores share the SAME Transformer implementation (pre-norm decoder-only from `core01.transformer`) but have INDEPENDENT configurations, weights, datasets, and training runs. This is "same architecture family, independent models" — NOT four distinct architectures.

**Speech Capability:** ZERO. No audio processing, speech recognition, or voice generation exists in the codebase.

---

## Core 1 (NexusAI Core-01)

### Architecture

**File:** `packages/ai-core/core01/transformer.py`
**Architecture:** Pre-norm decoder-only Transformer
**Configuration:** `packages/ai-core/models/nexusai_core_01/config/model_config.py`

**Parameters:**

- Embedding Dimension: 256
- Transformer Layers: 6
- Attention Heads: 8
- Feed-Forward Dimension: 1024
- Context Length: 512 tokens
- Vocabulary: 8,000 (BPE tokenizer)
- Dropout: 0.1

**Total Parameters:** 8,842,560 (8.8M)

### Training Status

**Checkpoint:** `packages/ai-core/models/checkpoints_core01_run3/checkpoint_final.pt`
**Size:** 102 MB
**Status:** PRETRAINING_COMPLETED
**Training Run:** core01_run3
**Epochs:** 3
**Global Steps:** 1,341
**Train Loss:** 4.4259
**Validation Loss:** 4.2169
**Timestamp:** 2026-11-08T20:50:13

**Tokenizer:** BPE 8K (SentencePiece)
**Location:** `packages/ai-core/data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model`

### Capabilities

**What It Does:**

- Text generation (autoregressive)
- Bengali-English-Banglish multilingual support
- Simple conversation handling
- Deterministic intent classification (greetings, farewells, identity, capability)

**What It Can Currently Do:**

- Generate text responses
- Detect language (Bengali/English/Mixed/Banglish)
- Classify intents (greeting, farewell, identity, capability, thanks, help)
- Perform simple arithmetic via deterministic handlers
- Basic conversation in three languages

**What It Cannot Do:**

- Speech recognition (NOT CAPABLE)
- Voice generation (NOT CAPABLE)
- Audio processing (NOT CAPABLE)
- Voice activity detection (NOT CAPABLE)
- Audio streaming (NOT CAPABLE)
- Complex reasoning beyond simple patterns
- External knowledge retrieval (RAG exists but not functional)

**Speech Capability:** NOT CAPABLE - Text-only model

### Inference Engine

**File:** `packages/ai-core/core01/inference.py`
**Device:** CPU (primary), GPU (supported)
**Latency:** ~45ms on CPU (estimated from runtime architecture)

### Model Quality

**Benchmark Performance:**

- Language match: 0.50 (50%)
- Bengali output: 0% (no Bengali generation in current model)
- Warnings: "undertrained", "NOT production-ready"

**Conclusion:** Early-stage model, not production-ready, requires further training.

---

## Core 2 (NexusAI Core-02)

### Architecture

**File:** `packages/ai-core/core01/transformer.py` (SHARED with Core 1)
**Configuration:** `packages/ai-core/models/nexusai_core_02/config/model_config.py`

**Parameters:**

- Embedding Dimension: 384 (larger than Core 1)
- Transformer Layers: 8 (more than Core 1)
- Attention Heads: 12 (more than Core 1)
- Feed-Forward Dimension: 1,536 (larger than Core 1)
- Context Length: 512 tokens
- Vocabulary: 8,000 (BPE tokenizer)
- Dropout: 0.1

**Total Parameters:** ~18-20M (estimated, larger than Core 1)

### Training Status

**Checkpoints:**

- `packages/ai-core/models/checkpoints_core02_sft_v1/checkpoint_final.pt`
- `packages/ai-core/models/checkpoints_core02_sft_v2/checkpoint_final.pt`

**Status:** INSTRUCTION_TUNING_COMPLETED
**Model Status in Config:** UNTRAINED (configuration level)

**Dataset:** `packages/ai-core/data/core02_reasoning/`

- Total: 2,650 records
- Train: 2,386
- Validation: 132
- Test: 132
- Categories: uncertainty, constraint, ordering, multistep, comparison, deduction, contradiction, planning
- Languages: English (1,667), Bengali (467), Banglish (252)

### Capabilities

**Specialization:** Reasoning and Decision Making

**What It Does:**

- Logical reasoning tasks
- Constraint satisfaction
- Ordering and sequencing
- Comparison tasks
- Deduction
- Multistep planning
- Uncertainty handling

**What It Can Currently Do:**

- Solve ordering problems (85.42% exact match on English)
- Handle uncertainty expressions (100% exact match)
- Constraint satisfaction (56.25% exact match)
- Bengali ordering (100% exact match on small sample)
- Banglish deduction (100% exact match on small sample)

**What It Cannot Do:**

- Speech recognition (NOT CAPABLE)
- Voice generation (NOT CAPABLE)
- Audio processing (NOT CAPABLE)
- Complex real-world reasoning (limited to template-based patterns)
- General knowledge (outside training templates)

**Speech Capability:** NOT CAPABLE - Text-only model

### Model Quality

**Evaluation:** `packages/ai-core/eval_reports/core02_sft_v2_eval.json`

- Overall exact match: 74.24%
- Overall contains: 84.85%
- Empty rate: 0%
- Sample size: 132

**Issues:**

- Repetition loops in some categories (constraint|en samples show severe repetition)
- Memorization of simple patterns
- Limited generalization

**Conclusion:** Good performance on template-based reasoning tasks, not suitable for speech.

---

## Core 3 (NexusAI Core-03)

### Architecture

**File:** `packages/ai-core/core01/transformer.py` (SHARED with Core 1)
**Configuration:** `packages/ai-core/models/nexusai_core_03/config/model_config.py`

**Parameters:**

- Embedding Dimension: 256 (same as Core 1)
- Transformer Layers: 6 (same as Core 1)
- Attention Heads: 8 (same as Core 1)
- Feed-Forward Dimension: 1,024 (same as Core 1)
- Context Length: 512 tokens
- Vocabulary: 8,000 (BPE tokenizer)
- Dropout: 0.1

**Total Parameters:** ~8.8M (same as Core 1)

### Training Status

**Checkpoints:**

- `packages/ai-core/models/checkpoints_core03_sft_v1/checkpoint_final.pt`
- `packages/ai-core/models/checkpoints_core03_sft_v2/checkpoint_final.pt`

**Status:** INSTRUCTION_TUNING_COMPLETED
**Model Status in Config:** UNTRAINED (configuration level)

**Dataset:** `packages/ai-core/data/core03_math/`

- Total: 1,750 records
- Train: 1,576
- Validation: 87
- Test: 87
- Categories: algebra, arithmetic, word problems, percentage, fraction
- Languages: English (1,123), Bengali (270), Banglish (183)

### Capabilities

**Specialization:** Mathematical Logic and Arithmetic

**What It Does:**

- Arithmetic operations
- Algebra problems
- Word problems
- Percentage calculations
- Fraction operations

**What It Can Currently Do:**

- Simple arithmetic (POOR - 0% exact match on English, 6.25% on Bengali)
- Algebra (66.67% exact match on small sample)
- Percentage (18.75% exact match)

**What It Cannot Do:**

- Speech recognition (NOT CAPABLE)
- Voice generation (NOT CAPABLE)
- Audio processing (NOT CAPABLE)
- Accurate arithmetic (POOR performance)
- Complex math beyond simple operations

**Speech Capability:** NOT CAPABLE - Text-only model

### Model Quality

**Evaluation:** `packages/ai-core/eval_reports/core03_sft_v2_eval.json`

- Overall exact match: POOR (variable by category)
- Arithmetic performance: 0% exact match (English), 6.25% (Bengali), 0% (Banglish)
- Algebra: 66.67% exact match (small sample of 6)

**Issues:**

- Very poor arithmetic performance
- Model generates incorrect numerical answers
- Not reliable for math operations

**Conclusion:** Poor performance on intended specialization, not suitable for speech.

---

## Core 4 (NexusAI Core-04)

### Architecture

**File:** `packages/ai-core/core01/transformer.py` (SHARED with Core 1)
**Configuration:** `packages/ai-core/models/nexusai_core_04/config/model_config.py`

**Parameters:**

- Embedding Dimension: 512 (largest among cores)
- Transformer Layers: 8 (more than Core 1)
- Attention Heads: 8 (same as Core 1)
- Feed-Forward Dimension: 2,048 (largest among cores)
- Context Length: 512 tokens
- Vocabulary: 8,000 (BPE tokenizer)
- Dropout: 0.1

**Total Parameters:** ~25-30M (largest among cores)

### Training Status

**Checkpoints:**

- `packages/ai-core/models/checkpoints_core04_sft_v1/checkpoint_final.pt`
- `packages/ai-core/models/checkpoints_core04_sft_v2/checkpoint_final.pt`
- `packages/ai-core/models/checkpoints_core04_sft_v3/checkpoint_final.pt`

**Status:** INSTRUCTION_TUNING_COMPLETED
**Model Status in Config:** UNTRAINED (configuration level)

**Dataset:** `packages/ai-core/data/core04_knowledge/`

- Total: 318 records
- Train: 256
- Validation: 31
- Test: 31
- Categories: explain, QA, summarize, uncertainty, classify
- Languages: Bengali (111), English (145)

### Capabilities

**Specialization:** Knowledge and Uncertainty

**What It Does:**

- Fact-based explanations
- Question answering
- Summarization
- Uncertainty acknowledgment
- Classification

**What It Can Currently Do:**

- Bengali explanations (100% exact match on small sample)
- English QA (90% exact match)
- English explanations (60% exact match, 80% contains)
- Bengali QA (77.78% exact match, 88.89% contains)

**What It Cannot Do:**

- Speech recognition (NOT CAPABLE)
- Voice generation (NOT CAPABLE)
- Audio processing (NOT CAPABLE)
- Live/current knowledge (static curated facts only)
- Classification (0% exact match on single sample)

**Speech Capability:** NOT CAPABLE - Text-only model

### Model Quality

**Evaluation:** `packages/ai-core/eval_reports/core04_sft_v3_seen_eval.json`

- QA performance: Good (90% exact match English, 77.78% Bengali)
- Explanation performance: Good (100% exact match Bengali, 60% English)
- Overall: Best performing core among the four

**Issues:**

- Classification poor (0% exact match)
- Limited to static curated facts
- No live/current knowledge

**Conclusion:** Best text performance among cores, but still text-only, not suitable for speech.

---

## Architecture Comparison

### Shared Implementation

**Finding:** All four Cores use the SAME Transformer implementation from `packages/ai-core/core01/transformer.py` (class `NexusAICore01`).

**Evidence:** `packages/ai-core/nexus_core.py` line 58:

```python
from core01.transformer import NexusAICore01
config = config or get_config(core_id)
model = NexusAICore01(config)
```

**Documentation Note:** `packages/ai-core/nexus_core.py` lines 4-8:

```
Honest architecture note: Core-02/03/04 currently share the Core-01
pre-norm decoder-only Transformer *implementation* but have INDEPENDENT
configurations, weights, datasets, training runs and checkpoints. This is
"same architecture family, independent models" — NOT four distinct
architectures. Documented as such; distinct architectures remain future work.
```

### Configuration Differences

| Parameter  | Core 1 | Core 2 | Core 3 | Core 4 |
| ---------- | ------ | ------ | ------ | ------ |
| d_model    | 256    | 384    | 256    | 512    |
| n_layers   | 6      | 8      | 6      | 8      |
| n_heads    | 8      | 12     | 8      | 8      |
| d_ff       | 1024   | 1536   | 1024   | 2048   |
| vocab_size | 8000   | 8000   | 8000   | 8000   |
| max_len    | 512    | 512    | 512    | 512    |

### Training Differences

| Aspect      | Core 1                 | Core 2             | Core 3             | Core 4                 |
| ----------- | ---------------------- | ------------------ | ------------------ | ---------------------- |
| Pretraining | COMPLETED              | NOT DONE           | NOT DONE           | NOT DONE               |
| SFT         | NOT DONE               | COMPLETED (v1, v2) | COMPLETED (v1, v2) | COMPLETED (v1, v2, v3) |
| Dataset     | Unified conversational | Reasoning          | Math               | Knowledge              |
| Records     | Thousands              | 2,650              | 1,750              | 318                    |

---

## Speech and Audio Capability Assessment

### Speech Recognition

**Status:** NOT CAPABLE

**Evidence:**

- No speech recognition models found in codebase
- No audio processing libraries found
- No audio input components found
- Search for "audio|speech|voice|microphone|sound" returned only dataset text mentions (e.g., "voice assistance" in conversation data, not actual speech processing)

**Conclusion:** None of the four Cores can perform speech recognition. A separate speech recognition model must be developed.

### Voice Generation

**Status:** NOT CAPABLE

**Evidence:**

- No text-to-speech models found in codebase
- No audio generation components found
- No audio output mechanisms found
- No waveform generation code found

**Conclusion:** None of the four Cores can generate voice. A separate text-to-speech model must be developed.

### Audio Processing

**Status:** NOT CAPABLE

**Evidence:**

- No audio processing libraries (librosa, pydub, etc.) found
- No voice activity detection code found
- No audio streaming components found
- No audio buffers or segmentation code found

**Conclusion:** No audio processing capabilities exist. A complete audio processing pipeline must be developed.

---

## Existing Speech-Related Components

### Search Results

Search for "audio|speech|voice|microphone|sound" (case-insensitive) in `packages/ai-core` returned:

**28 files matched:**

- Dataset files (training data text mentions)
- Documentation files
- Safety system (mentions "audio" in safety context - NOT actual audio processing)

**Conclusion:** All matches are text-only references in training data or documentation. No actual audio processing code exists.

### Audio Files

**Search:** `find_file_by_name` for `**/*audio*`
**Result:** No files found

**Conclusion:** No audio files, audio datasets, or audio processing code exist in the repository.

---

## Model Routing and Orchestration

### Current Router

**File:** `packages/ai-core/ml-service/model_router.py`
**Class:** `NexusBrain`

**Routing Logic:**

1. Language detection (Bengali/English/Banglish/Mixed)
2. Intent classification (Greeting, Farewell, Math, Reasoning, Knowledge, etc.)
3. Deterministic handlers for simple intents
4. Specialist model routing:
   - MATH → Core 3
   - REASONING → Core 2
   - KNOWLEDGE → Core 4
5. Primary model fallback: Core 1
6. Fallback model: nexus-medium (legacy)

**Evidence:** Lines 163-166:

```python
SPECIALISTS = {"MATH":"nexus-core-03","REASONING":"nexus-core-02","KNOWLEDGE":"nexus-core-04"}
NEURAL_ONLY_SPECIALISTS = {"MATH":"nexus-core-03","KNOWLEDGE":"nexus-core-04"}
NEURAL_ONLY_ELIGIBLE = ["nexus-core-01","nexus-core-03","nexus-core-04"]
```

**Note:** Core 2 excluded from neural-only mode due to template-based limitations.

### Model Registry

**File:** `packages/ai-core/ml-service/model_registry.py`
**Purpose:** Registry-driven model loading and validation
**Supported Models:**

- nexus-core-01
- nexus-core-02
- nexus-core-03
- nexus-core-04
- nexus-medium (legacy)

**Speech Model Support:** NOT SUPPORTED - No speech models registered

---

## Capability Matrix

| Capability               | Core 1        | Core 2  | Core 3  | Core 4  |
| ------------------------ | ------------- | ------- | ------- | ------- |
| Text Generation          | ✓             | ✓       | ✓       | ✓       |
| Bengali Support          | ✓             | ✓       | ✓       | ✓       |
| English Support          | ✓             | ✓       | ✓       | ✓       |
| Banglish Support         | ✓             | ✓       | ✓       | ✓       |
| Conversation             | ✓             | ✓       | ✓       | ✓       |
| Reasoning                | Limited       | ✓       | Limited | Limited |
| Math                     | Deterministic | Limited | POOR    | Limited |
| Knowledge                | Limited       | Limited | Limited | ✓       |
| Speech Recognition       | ✗             | ✗       | ✗       | ✗       |
| Voice Generation         | ✗             | ✗       | ✗       | ✗       |
| Audio Processing         | ✗             | ✗       | ✗       | ✗       |
| Voice Activity Detection | ✗             | ✗       | ✗       | ✗       |
| Audio Streaming          | ✗             | ✗       | ✗       | ✗       |

**Key:**

- ✓ = Capable
- Limited = Partially capable with limitations
- POOR = Capable but poor performance
- ✗ = Not capable

---

## Conclusion for Voice System

### Current State

**All four Cores are text-only Transformer language models.** None have speech recognition, voice generation, or audio processing capabilities.

### Suitability for Voice System

**Direct Use:** NOT SUITABLE

- Cannot perform speech recognition
- Cannot generate voice
- Cannot process audio

**Indirect Use:** SUITABLE for Language Understanding

- Core 1: General conversation and language understanding
- Core 2: Reasoning and decision-making in responses
- Core 3: Mathematical reasoning in responses (if performance improved)
- Core 4: Knowledge retrieval in responses

**Required New Components:**

1. Speech Recognition Model (ASR) - must be developed independently
2. Voice Generation Model (TTS) - must be developed independently
3. Audio Processing Engine - must be developed independently
4. Voice Activity Detection - must be developed independently
5. Audio Streaming Pipeline - must be developed independently

### Architecture Recommendation

**Proposed Voice System Architecture:**

```
User Speech
    ↓
Audio Capture (Web Audio API)
    ↓
Audio Processing Engine (NEW)
    ↓
Voice Activity Detection (NEW)
    ↓
NexusAI Speech Recognition Model (NEW)
    ↓
Text Transcript
    ↓
Language Detection (existing)
    ↓
Intent Classification (existing)
    ↓
Core 1/2/3/4 Routing (existing)
    ↓
Text Response Generation
    ↓
NexusAI Voice Generation Model (NEW)
    ↓
Audio Output
    ↓
User Hears Response
```

**Existing Components Reused:**

- Language detection
- Intent classification
- Model routing
- Core 1/2/3/4 for text processing

**New Components Required:**

- Audio processing engine
- Speech recognition model
- Voice generation model
- Voice activity detection
- Audio streaming pipeline

---

## Classification

| Finding                           | Classification       |
| --------------------------------- | -------------------- |
| Core 1 architecture               | VERIFIED             |
| Core 2 architecture               | VERIFIED             |
| Core 3 architecture               | VERIFIED             |
| Core 4 architecture               | VERIFIED             |
| Shared Transformer implementation | VERIFIED             |
| Independent weights per core      | VERIFIED             |
| Core 1 training status            | VERIFIED             |
| Core 2 training status            | VERIFIED             |
| Core 3 training status            | VERIFIED             |
| Core 4 training status            | VERIFIED             |
| Speech recognition capability     | VERIFIED NOT CAPABLE |
| Voice generation capability       | VERIFIED NOT CAPABLE |
| Audio processing capability       | VERIFIED NOT CAPABLE |
| Model routing logic               | VERIFIED             |
| No audio files in repository      | VERIFIED             |
| No audio processing code          | VERIFIED             |

---

**Audit Completed:** 2026-11-20
**Next Phase:** Independent Voice System Architecture Design
