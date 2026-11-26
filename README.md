<div align="center">

# 🧠 NexusAI

### An Independently Developed AI Brain

_Own weights. Own code. Own data. No external AI APIs._

[![Models](https://img.shields.io/badge/models-5%20cores-blue)](<>)
[![License](https://img.shields.io/badge/status-experimental-orange)](<>)
[![Inference](https://img.shields.io/badge/inference-CPU%20verified-brightgreen)](<>)

</div>

---

## Table of Contents

- [1. Project Identity](#1-project-identity)
- [2. Architecture Overview](#2-architecture-overview)
- [3. Model Inventory](#3-model-inventory)
- [4. Current Capabilities](#4-current-capabilities)
- [5. Technology Stack](#5-technology-stack)
- [6. Requirements](#6-requirements)
- [7. Local Setup Guide](#7-local-setup-guide)
- [8. Running NexusAI](#8-running-nexusai)
- [9. Dataset Documentation](#9-dataset-documentation)
- [10. Model Training Guide](#10-model-training-guide)
- [11. Model Evaluation Guide](#11-model-evaluation-guide)
- [12. Backup & Recovery](#12-backup--recovery)
- [13. Google Colab Training Package](#13-google-colab-training-package)
- [14. NexusAI Search Engine](#14-nexusai-search-engine)
- [15. Development & Contributing](#15-development--contributing)
- [16. Known Limitations](#16-known-limitations)
- [17. Roadmap](#17-roadmap)
- [18. Future Architecture Roadmap](#18-future-architecture-roadmap)
- [19. Documentation Index](#19-documentation-index)
- [20. License & Credits](#20-license--credits)
- [বাংলা briefly — Project Overview](#বাংলায়-সংক্ষিপ্ত-পরিচিতি)
- [বাংলা সম্পূর্ণ — প্রকল্প পরিচিতি](#বাংলায়-সম্পূর্ণ-প্রকল্প-পরিচিতি)

---

## 1. Project Identity

**NexusAI** is a full-stack application whose goal is to become a genuinely independent artificial intelligence — an "AI Brain" owned end-to-end by the project: model architectures, weights, tokenizer, datasets, training pipeline, inference engine, and application.

### Core principles

- **No external AI inference.** No OpenAI, Anthropic, Gemini, or any third-party model API anywhere in the response path. Every neural token is produced by NexusAI's own weights running NexusAI's own code.
- **Honest labeling.** Deterministic handlers (greetings, math tools, metadata answers) are explicitly labeled as such in routing traces — never disguised as neural output.
- **Evidence over claims.** Every capability claim in this repository links to a reproducible test, checkpoint hash, or benchmark report.
- **Ownership.** All checkpoints carry SHA-256 provenance; weights are distributed through controlled channels (Git LFS / out-of-band bundles), not silently.

### Current development status

**PARTIALLY VERIFIED foundation.** The complete pipeline — web app → API → model registry/router → ML service → neural inference — is implemented and tested end-to-end. All four model cores strict-load and produce genuine neural text. **No core is yet a working conversational model** — see [§14 Known Limitations](#14-known-limitations) for the honest, measured assessment.

> All architecture diagrams in this README are original NexusAI project documentation assets, created for this repository.

---

## 2. Architecture Overview

```mermaid
flowchart TD
    U([User]) --> W["🌐 Web App<br/>Next.js 15 · React 19<br/>port 3000"]
    W --> A["⚡ API<br/>Fastify + TypeScript<br/>port 4000"]
    A --> M["🧠 ML Service<br/>FastAPI + PyTorch<br/>port 8000"]
    M --> R{"Model Router<br/>language → intent"}
    R -->|"MATH intent"| C3["Core-03<br/>8.8M · math SFT"]
    R -->|"KNOWLEDGE intent"| C4["Core-04<br/>33.4M · knowledge SFT"]
    R -->|"REASONING intent"| C2["Core-02<br/>20.3M · reasoning SFT"]
    R -->|"default / neural-only"| C1["Core-01<br/>8.8M · base LM"]
    R -->|"legacy fallback"| MD["Medium<br/>2.5M · fallback only"]
    R -.->|"labeled deterministic<br/>(never neural)"| D["Deterministic handlers<br/>greeting / math tool / metadata"]
    C1 & C2 & C3 & C4 & MD --> T["Shared Transformer<br/>core01/transformer.py"]
    T --> TK["Tokenizer<br/>SentencePiece BPE · 8K vocab"]
    T --> CK[("Checkpoints *.pt<br/>+ SHA-256 provenance")]
```

**Key accuracy note:** Core-01 through Core-04 are **four separately configured model instances with different weights and sizes sharing ONE Transformer implementation** (`packages/ai-core/core01/transformer.py`). They are not four different architectures. Core-05 is a _proposed_ future model — not implemented.

### Request-to-response flow

```mermaid
sequenceDiagram
    participant U as User
    participant W as Web (3000)
    participant A as API (4000)
    participant M as ML Service (8000)
    participant R as Router
    participant C as Neural Core
    U->>W: chat message
    W->>A: POST /api/v1/chat
    A->>M: POST /inference or /orchestrate
    M->>R: brain.respond(message, neural_only?)
    R->>C: registry.generate(model_id, prompt)
    C-->>R: neural text + provenance (checkpoint, sha256)
    R-->>M: response + trace (route, model_used, neural_ran)
    M-->>A: InferenceResponse
    A-->>W: stored + returned
    W-->>U: rendered reply
```

---

## 3. Model Inventory

All values verified 2026-11-18 by strict `load_state_dict(strict=True)` + SHA-256 validation (`ml-service/model_registry.py`).

| Model             | Params     | Architecture (shared impl, own config) | Checkpoint                                                | Strict load | Generation                   | Specialization         | Known limitations                                                                     |
| ----------------- | ---------- | -------------------------------------- | --------------------------------------------------------- | ----------- | ---------------------------- | ---------------------- | ------------------------------------------------------------------------------------- |
| **nexus-core-01** | 8,842,560  | d256·L6·H8·ff1024·len512               | `checkpoints_core01_run3/checkpoint_final.pt` (Git LFS)   | ✅ VERIFIED | ⚠️ PARTIAL (38/56 non-empty) | general/base LM        | undertrained; English-biased word salad; immediate-EOS on many chat prompts           |
| **nexus-core-02** | 20,347,712 | d384·L8·H12·ff1536·len512              | `checkpoints_core02_sft_v2/checkpoint_final.pt` (Git LFS) | ✅ VERIFIED | ⚠️ PARTIAL                   | reasoning specialist   | template collapse — ~5 memorized responses for all prompts; 60% train-set duplication |
| **nexus-core-03** | 8,842,560  | d256·L6·H8·ff1024·len512               | `checkpoints_core03_sft_v2/checkpoint_final.pt` (Git LFS) | ✅ VERIFIED | ⚠️ PARTIAL                   | mathematics specialist | emits bare numbers; **9.2%** held-out numeric accuracy                                |
| **nexus-core-04** | 33,419,072 | d512·L8·H8·ff2048·len512               | `checkpoints_core04_sft_v3/checkpoint_final.pt` (Git LFS) | ✅ VERIFIED | ⚠️ PARTIAL                   | knowledge/memorization | prompt-insensitive recall over 318-record curated KB                                  |
| **nexus-medium**  | 2,452,544  | d128·L2·H2·ff512·len128                | `checkpoints_medium/final_model.pt`                       | ✅ VERIFIED | ❌ WEAK (4/24)               | legacy fallback only   | gibberish-prone; retained as emergency fallback                                       |

**Tokenizer (shared):** SentencePiece BPE, vocab 8,000 — `data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model`; pad=0, unk=1, bos=2, eos=3. Known limits: Banglish fragmentation, UNK on unseen foreign scripts.

---

## 4. Current Capabilities

### ✅ Implemented & verified

- Four-core model registry with SHA-256-gated loading and strict state-dict checks
- Language→intent model router with honest provenance traces
- `neural_only` chat mode — neural cores only, explicit failure errors, zero deterministic substitution
- CPU inference for all registered models
- SFT dataset serialization with response-only loss masking
- Pretraining driver with zero-step completion guard
- Colab GPU training cells with authorization + checkpoint-hash gates (Run4 prepared, not executed)
- Reproducible verification suites (`evaluation/`, `tests/four_core/`)
- Session preservation on transient backend failures (401/403-only logout)
- Bounded AI-request timeout + clean user-cancel handling in chat UI
- Neural output validation: language-mismatch, degenerate-repetition, markup-leak, and English low-relevance rejection with honest fallback
- Git LFS distribution of all five registered cores

### ⚠️ Implemented but partially verified

- Neural text generation (mechanically verified; semantically weak — see §14)
- Bengali generation (works mechanically; quality limited to core-04's memorized KB sentences)
- Multi-turn (single-turn inference path; context only via inline history text)
- API↔ML integration (verified live: `/inference` → routed neural response)

### 📋 Planned (not implemented)

- Dataset V5 construction · Core-05 model · Core-01 Run5/SFT · KV-cache decoding · quantized inference · public model API · agent/voice capabilities · consent-based memory runtime

### ❌ Not implemented

- External AI provider integration (intentionally — prohibited by design)
- Production-grade conversational quality (no core qualifies)

---

## 5. Technology Stack

### Current (verified)

| Layer        | Technology                                                |
| ------------ | --------------------------------------------------------- |
| Web          | Next.js 15, React 19, TypeScript                          |
| API          | Fastify, TypeScript, pnpm 11 workspaces                   |
| ML service   | FastAPI, PyTorch 2.x, SentencePiece, uvicorn              |
| Model        | Custom decoder-only Transformer (`core01/transformer.py`) |
| Tokenizer    | SentencePiece BPE 8K (own trained asset)                  |
| Database     | Neon PostgreSQL (schema `nexus`)                          |
| Monorepo     | pnpm workspaces: `apps/{web,api,worker}`, `packages/*`    |
| GPU training | Google Colab (temporary, authorized cells only)           |

### Recommended future additions

See `docs/architecture/future/NEXUSAI_RECOMMENDED_TECHNOLOGY_STACK.md` — includes KV caching, gradient checkpointing, dataset near-dup tooling, CI, and optional C++/CUDA/Triton paths _only where profiling justifies_. **No external AI services are recommended anywhere.**

---

## 6. Requirements

| Requirement | Verified value                                                                    |
| ----------- | --------------------------------------------------------------------------------- |
| OS          | Windows/Linux/macOS (developed on Windows)                                        |
| Node.js     | ≥22 <25 (verified on v24.15.0)                                                    |
| pnpm        | 11.x (verified 11.19.0)                                                           |
| Python      | 3.11–3.14 (verified 3.14.6)                                                       |
| PyTorch     | ≥2.0 CPU; CUDA build for GPU training                                             |
| RAM         | ~8 GB comfortable for CPU inference of all cores (core-04 peaks ~775 MB)          |
| GPU         | not required for inference; T4-class for authorized Colab training                |
| Storage     | ~2 GB for code+datasets; ~1 GB for checkpoints; check `du` before cloning corpora |

---

## 7. Local Setup Guide

> Beginner-friendly. All commands verified against this repository.

### Step 1 — Prerequisites

Install [Node.js 22–24](https://nodejs.org), [pnpm](https://pnpm.io) (`npm i -g pnpm`), and [Python 3.11+](https://python.org) with pip.

### Step 2 — Clone

```bash
git clone https://github.com/mrhasibuldev/ai-breand.git
cd ai-breand
git lfs install        # required once — model checkpoints are Git LFS objects
git lfs pull           # downloads ~430 MB of checkpoints + tokenizer
```

### Step 3 — Install JS dependencies

```bash
pnpm install
```

### Step 4 — Python ML environment

```bash
cd packages/ai-core/ml-service
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/macOS
pip install -r requirements.txt
```

### Step 5 — Environment variables

```bash
cp .env.example .env            # then edit .env with YOUR values
```

Minimum for local dev: `DATABASE_URL` (Neon), `COOKIE_SECRET` (`openssl rand -base64 32`), `AI_SERVICE_URL=http://127.0.0.1:8000`. **Never commit `.env`.**

### Step 6 — Start services (three terminals)

```bash
pnpm dev            # web (3000) + api (4000) + worker
pnpm dev:ml         # ML service (8000)
```

### Step 7 — Verify

```bash
curl http://127.0.0.1:8000/health        # {"status":"ok",...}
curl http://127.0.0.1:8000/model/status  # Core-01 loaded, 8,842,560 params
curl http://localhost:4000/health        # API (if exposed)
open http://localhost:3000               # web app
```

---

## 8. Running NexusAI

| Service | Command                                            | Port | Health check                       |
| ------- | -------------------------------------------------- | ---- | ---------------------------------- |
| Web     | `pnpm --filter @nexusai/web dev` (or `pnpm dev`)   | 3000 | open browser                       |
| API     | `pnpm --filter @nexusai/api dev`                   | 4000 | `GET /health`                      |
| ML      | `cd packages/ai-core/ml-service && python main.py` | 8000 | `GET /health`, `GET /model/status` |

**Model selection** is automatic via `model_router.py`: language detection → intent classification → specialist (core-03 math / core-04 knowledge / core-02 reasoning) or primary core-01; `nexus-medium` is the labeled legacy fallback. `neural_only=True` (env `NEURAL_ONLY_CHAT`) restricts to neural cores with explicit error on failure.

**Test inference directly:**

```bash
curl -X POST http://127.0.0.1:8000/inference \
  -H "Content-Type: application/json" \
  -d '{"message":"What is artificial intelligence?"}'
# → response + "model":"NexusBrain/nexus-core-04" provenance
```

**Logs:** ML service prints to stdout; API logs `[API]`; use `pnpm dev` parallel output.

**Common failures:** `ModuleNotFoundError` → install ml-service requirements; `CHECKPOINT missing` → run `git lfs pull` (core checkpoints are Git LFS objects; medium is a regular git file); `COOKIE_SECRET required` → set in `.env`; poor responses → expected, see §14.

---

## 9. Dataset Documentation

| Dataset                      | Location                                             | Records (verified)                                 | Status                                                                                                         |
| ---------------------------- | ---------------------------------------------------- | -------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| Core-02 reasoning SFT        | `packages/ai-core/data/core02_reasoning/`            | 2,386 train / 132 val / 132 test                   | ⚠️ 60% exact-duplicate train records (documented defect)                                                       |
| Core-03 math SFT             | `packages/ai-core/data/core03_math/`                 | 1,576 / 87 / 87                                    | ⚠️ 18% duplicates; 1 cross-split leak                                                                          |
| Core-04 knowledge SFT        | `packages/ai-core/data/core04_knowledge/` (+`_full`) | 256 / 31 / 31 (+318 full)                          | clean; small curated KB                                                                                        |
| Unified conversational V1–V4 | `data/unified_conversational/v{1..4}/`               | manifests+checksums committed; `.jsonl` gitignored | verified structure; V1≈645, V2≈1,054, V3/V4 record-dir format                                                  |
| **V5**                       | —                                                    | —                                                  | ❌ **NOT CONSTRUCTED** — builders exist (`build_unified_conv_v5*.py`), dataset absent; next authorized mission |

Format: JSONL `{"messages":[{"role":"user","content":...},{"role":"assistant","content":...}], ...}` with `dataset_manifest.json` + `checksums.sha256` per dataset. Splits are content-hash based; leakage checked (essentially clean). `*.jsonl` is gitignored by policy — datasets distribute out-of-band; manifests and checksums are committed.

---

## 10. Model Training Guide

> **Documentation only — no training was run for this release.** Commands below reference existing scripts; GPU runs require separate authorization.

### Concepts

- **Checkpoint**: a `.pt` file containing `model_state_dict` + optimizer/scheduler/RNG state + metadata (epoch, step, loss, status). Verified by SHA-256 sidecars.
- **Tokenizer**: SentencePiece BPE model file (`sp_bpe_8k.model`) — maps text↔token IDs. Trained once; treated as a fixed asset.
- **Pretraining**: next-token prediction on raw corpus (`core01/pretraining_driver.py`, `training.py`).
- **SFT**: supervised fine-tuning on conversations with response-only loss masking (`core01/sft_dataset.py`).
- **Instruction tuning / reasoning training**: SFT variants requiring appropriately formatted datasets (V5 roadmap).

### Existing verified pipeline

1. **Prepare data** — builders `packages/ai-core/data/build_*.py` emit `train/validation/test.jsonl` + manifest + checksums.
2. **Validate** — check manifest counts, duplicates, split leakage (see §9 findings).
3. **Configure** — per-core config in `models/nexusai_core_0X/config/model_config.py`.
4. **Train (CPU smoke / Colab GPU)** — `core01/training.py` supports AMP, grad-accum, resume, zero-step guard. Colab cells in `docs/notebooks/` (e.g., `COLAB_RUN4_TRAIN_CELL.py` — authorization-gated, verifies Run3 checkpoint SHA-256 before resuming).
5. **Checkpoint** — versioned dirs `checkpoints_core0X_<run>/`; never overwrite.
6. **Evaluate** — `eval_core.py`, `four_core_test_suite.py`, verification scripts (§11).
7. **Deploy locally** — register in `model_registry.py` with SHA-256; CPU inference verified path.

### Core-05 (PLANNED — not implemented)

Audit complete (`docs/architecture/audits/NEXUSAI_CORE05_STAGE0_TRAINING_READINESS_AUDIT.md`): ~45.9M params designed, **blocked on missing Dataset V5**. No config/weights exist.

---

## 11. Model Evaluation Guide

```bash
# Five-model strict-load + generation matrix (24 prompts × 5 models)
python packages/ai-core/evaluation/verify_four_core_generation.py \
  --models nexus-core-01,nexus-core-02,nexus-core-03,nexus-core-04,nexus-medium \
  --max-new-tokens 48 --out eval_reports/stage1_four_core_generation.json

# Held-out per-core suite + numeric oracle (core-03)
python packages/ai-core/evaluation/four_core_test_suite.py \
  --out eval_reports/four_core_test_suite.json

# Repair/regression tests (13 tests)
python packages/ai-core/tests/four_core/test_generation_repairs.py
```

**Reading results:** `strict_load` = state-dict compatibility; `generated_text` = genuine neural output (UTF-8 preserved); `EMPTY_OUTPUT` = model emitted EOS immediately; `numeric_oracle` = deterministic math check (verifies, never replaces, the model); `surface_sim` = token overlap with references (NOT a correctness metric for template models). Latest reports: `eval_reports/stage1_four_core_generation_postfix.json`, `four_core_test_suite.json`.

---

## 12. Backup & Recovery

- **What to back up:** source, configs, tokenizer, all `checkpoints_*/`, datasets (incl. gitignored `.jsonl`), docs, eval reports, `.env.example` (never real `.env`).
- **Verified backup (2026-11-18):** `C:\Users\Nusaiba\Desktop\nexusai_backup_20261118\nexusai_full_backup_20261118.zip` — 1.88 GB, 1,543 files, SHA-256 manifest, `testzip()` OK, checkpoint hashes verified inside archive.
- **Checkpoint integrity:** every `.pt` has a `.sha256` sidecar; registry re-hashes on `validate()`.
- **Restore:** unzip backup over repo root, or copy individual checkpoint dirs back; verify hashes before use.
- **Never** overwrite a checkpoint in place — write new versioned dirs.

---

## 13. Google Colab Training Package

### 📦 All-In-One Training Package

A complete, pre-extracted training package for autonomous NexusAI training on Google Colab T4 GPU.

```mermaid
flowchart TD
    A[Local: NexusAI_AllInOne_Package.zip] --> B[Upload to Google Drive]
    B --> C[Extract in Drive]
    C --> D[Upload Notebook to Colab]
    D --> E[Set T4 GPU]
    E --> F[Run Training Cell]
    F --> G[Auto: Mount Drive]
    G --> H[Auto: Detect GPU & VRAM]
    H --> I[Auto: Select Architecture]
    I --> J[Auto: Verify Files]
    J --> K[Auto: Launch Training]
    K --> L[Monitor Progress]
    L --> M[Final Report]
    M --> N[Download Checkpoint]
    style A fill:#e1f5ff
    style B fill:#fff4e6
    style C fill:#fff4e6
    style D fill:#fff4e6
    style E fill:#fff4e6
    style F fill:#90ee90
    style G fill:#a5d6a7
    style H fill:#a5d6a7
    style I fill:#a5d6a7
    style J fill:#a5d6a7
    style K fill:#d1c4e9
    style L fill:#f8d7da
    style M fill:#ffd1dc
    style N fill:#ce93d8
```

### 📁 Package Location

**Local:**
```
C:\Users\Nusaiba\Desktop\Ai Breand\packages\ai-core\training_bundle\NexusAI_AllInOne_Package.zip
```

**Size:** 141MB

### 📦 Package Contents (Pre-Extracted)

- Training scripts (with max_steps bug fix)
- Datasets (60K training documents)
- Tokenizer (BPE 8K)
- Baseline checkpoint
- Autonomous training notebook
- Complete README guide

**No nested ZIPs — everything is ready to run.**

### 🚀 Quick Start (4 Steps)

1. **Upload to Drive** → `MyDrive/` → Upload ZIP → Extract
2. **Upload to Colab** → Upload notebook from extracted folder
3. **Set GPU** → Runtime → T4 GPU → Save → Restart
4. **Run** → First cell → Authorize Drive → Training auto-starts

### 📊 Expected Training Time

| Architecture | Params | Steps | Time (T4 GPU) |
|---|---|---|---|
| Core-01 | 8.97M | 5000 | 45-90 min |
| Core-01-Small | 13.5M | 5000 | 60-120 min |

### 📋 Training Workflow

1. **Auto-Detection:** GPU type, VRAM, CUDA, PyTorch
2. **Auto-Selection:** Largest architecture that fits (Core-01 or Core-01-Small)
3. **Auto-Verification:** max_steps fix, training files, checkpoint resume
4. **Auto-Execution:** Training launch with proper configuration
5. **Auto-Recovery:** Resume from last checkpoint if interrupted
6. **Auto-Save:** Checkpoints every 500 steps to Drive

### 📁 Output Location (Drive)

```
MyDrive/NexusAI/Training/nexusai_auto_*/checkpoints/checkpoint_final.pt
```

### 📖 Full Documentation

See `packages/ai-core/training_bundle/NexusAI_AllInOne_Package/README.md` for detailed step-by-step instructions, troubleshooting, and expected outputs.

---

## 14. NexusAI Search Engine

### 🌐 Independent Self-Developed Search Engine

NexusAI Search is a genuinely independent search engine that operates entirely on its own infrastructure. It does not rely on any external search APIs, third-party search providers, or paid search services.

### 🔒 Strict Policy Compliance

**STRICTLY PROHIBITED:**
- ❌ Google Search API
- ❌ Bing Search API
- ❌ Brave Search API
- ❌ SerpAPI
- ❌ Any third-party search API or paid search provider
- ❌ External AI models or AI APIs
- ❌ Third-party hosted search infrastructure
- ❌ Paid search subscriptions or metered search services

**REQUIRED SELF-DEVELOPED COMPONENTS:**
- ✅ NexusAI Web Crawler
- ✅ NexusAI HTML Content Extraction Engine
- ✅ NexusAI Document Processing Engine
- ✅ NexusAI Search Index
- ✅ NexusAI Search Database
- ✅ NexusAI Query Processing Engine
- ✅ NexusAI Ranking Algorithm
- ✅ NexusAI Knowledge Retrieval Engine
- ✅ NexusAI Search Intelligence
- ✅ NexusAI Search Interface

### 🏗️ Architecture

```mermaid
flowchart TD
    U[User Query] --> QPE[Query Processing Engine]
    QPE --> QAE[Query Analysis Engine]
    QAE --> AI[NexusAI Model<br/>Query Understanding]
    AI --> QS[Query Semantics]
    QS --> SI[Search Index<br/>Inverted Index + BM25]
    SI --> RE[Ranking Engine<br/>TF-IDF + Freshness]
    RE --> KR[Knowledge Retrieval]
    KR --> SRI[Search Response Interface]
    SRI --> U
    
    WC[Web Crawler<br/>robots.txt + Rate Limits] --> HE[HTML Extractor]
    HE --> DP[Document Processor]
    DP --> SI
    DP --> DB[Search Database<br/>SQLite]
    
    subgraph "Independent Components"
        QPE
        QAE
        AI
        SI
        RE
        KR
        WC
        HE
        DP
        DB
    end
    
    style U fill:#e1f5ff
    style SRI fill:#90ee90
    style WC fill:#fff4e6
    style HE fill:#fff4e6
    style DP fill:#fff4e6
    style DB fill:#ffd1dc
```

### 📦 Component Details

#### 1. NexusAI Web Crawler
- **Location:** `packages/ai-core/search/crawler/crawler.py`
- **Features:**
  - Robots.txt parser and compliance
  - Rate limiting per domain
  - User-agent management
  - Respect of website terms
  - Privacy-aware crawling
  - Crawl depth control
  - URL deduplication
  - Retry logic with exponential backoff
- **Protocol:** HTTP/HTTPS only, standard web protocols

#### 2. HTML Content Extraction Engine
- **Location:** `packages/ai-core/search/extractor/extractor.py`
- **Features:**
  - HTML parsing with BeautifulSoup
  - Script/style removal
  - Navigation cleanup
  - Boilerplate removal
  - Text normalization
  - Metadata extraction (title, description, keywords)
  - Link extraction

#### 3. Document Processing Engine
- **Location:** `packages/ai-core/search/processor/processor.py`
- **Features:**
  - Text tokenization
  - Language detection (Bengali, English, Banglish)
  - Sentence segmentation
  - Chunking with overlap
  - Duplicate detection
  - Content quality scoring
  - Text normalization
- **Technology:** NLTK (local libraries only, no external AI APIs)

#### 4. Search Index
- **Location:** `packages/ai-core/search/indexer/indexer.py`
- **Features:**
  - Inverted index (word → document mapping)
  - BM25 scoring for relevance ranking
  - TF-IDF calculation
  - Position-based scoring
  - Freshness-based ranking
  - Persistent storage

#### 5. Search Database
- **Location:** `packages/ai-core/search/database/database.py`
- **Technology:** SQLite (local, no external database required)
- **Schema:**
  - `documents`: id, url, title, content, crawl_date, checksum
  - `chunks`: id, document_id, content, position
  - `inverted_index`: term, document_id, frequency, position
  - `metadata`: key, value

#### 6. Query Processing Engine
- **Location:** `packages/ai-core/search/query/processor.py`
- **Features:**
  - Query tokenization
  - Stop word removal (English + Bengali)
  - Query expansion with synonyms
  - Boolean operator detection (AND, OR, NOT)
  - Phrase query detection
  - Language detection

#### 7. Ranking Algorithm
- **Location:** `packages/ai-core/search/ranking/ranking.py`
- **Components:**
  - TF-IDF: Term frequency-inverse document frequency
  - BM25: Okapi BM25 scoring
  - Freshness bonus: More recent documents score higher
  - Position weighting: Earlier matches score higher
  - Combined scoring with configurable weights

#### 8. Main Search Engine
- **Location:** `packages/ai-core/search/engine.py`
- **Integration:** All components unified into `NexusAISearch` class
- **Methods:**
  - `crawl_and_index()`: Crawl websites and index content
  - `search()`: Search for documents matching query
  - `get_stats()`: Get search engine statistics

### 🔧 Technology Stack

| Component | Technology | Notes |
|-----------|-----------|-------|
| Crawler | Python + requests + urllib.robotparser | Standard HTTP library |
| HTML Extractor | BeautifulSoup / lxml | Local HTML parsing |
| Document Processor | NLTK | Local NLP libraries |
| Search Index | Custom Python + SQLite | Self-developed |
| Database | SQLite | Local, no external DB |
| Query Engine | Python string processing | Self-developed |
| Ranking | TF-IDF, BM25 (custom) | Self-developed algorithms |
| AI Integration | NexusAI Core-01 | Own model |

### 📁 File Structure

```
packages/ai-core/search/
├── __init__.py
├── engine.py                 # Main search engine integration
├── crawler/
│   ├── __init__.py
│   └── crawler.py            # Web crawler with robots.txt
├── extractor/
│   ├── __init__.py
│   └── extractor.py          # HTML content extraction
├── processor/
│   ├── __init__.py
│   └── processor.py          # Document processing
├── database/
│   ├── __init__.py
│   └── database.py           # SQLite database
├── indexer/
│   ├── __init__.py
│   └── indexer.py            # Inverted index with BM25
├── query/
│   ├── __init__.py
│   └── processor.py          # Query processing
├── ranking/
│   ├── __init__.py
│   └── ranking.py            # Ranking algorithm
├── tests/
│   └── test_search.py        # Test suite
└── requirements.txt           # Dependencies
```

### 🧪 Testing

Run the search engine test:

```bash
cd packages/ai-core
python search/tests/test_search.py
```

**Test Coverage:**
- ✅ HTML extraction
- ✅ Document processing
- ✅ Query processing
- ✅ Ranking algorithm
- ✅ Search integration

### 📊 Usage Example

```python
from search.engine import NexusAISearch

# Initialize search engine
search = NexusAISearch(db_path="nexusai_search.db")

# Crawl and index websites
search.crawl_and_index(
    seed_urls=["https://example.com"],
    max_pages=100
)

# Search for documents
results = search.search("NexusAI search engine", top_k=10)

# Display results
for result in results:
    print(f"Title: {result['title']}")
    print(f"URL: {result['url']}")
    print(f"Snippet: {result['snippet']}")
    print(f"Score: {result['score']:.4f}")
    print()

# Get statistics
stats = search.get_stats()
print(f"Documents: {stats['database']['documents']}")
print(f"Chunks: {stats['database']['chunks']}")
print(f"Unique terms: {stats['database']['unique_terms']}")

# Close database
search.close()
```

### 🔒 Privacy and Ethics

- **No tracking:** No user query logging for advertising
- **No third-party:** No external search provider access
- **Respect robots.txt:** Crawler respects website policies
- **Rate limiting:** Respects server load
- **Source attribution:** All answers cite sources
- **Transparency:** Clear indication of indexed coverage

### ⚠️ Limitations and Honest Reporting

- **Coverage:** Progressive indexing, not complete internet coverage
- **Freshness:** Index update frequency depends on crawl schedule
- **Crawl Rate:** Conservative to respect server resources
- **Quality:** Answer quality depends on NexusAI model training
- **Language:** Best for Bengali, English, Banglish — other languages via basic tokenization

### 📖 Full Documentation

See `docs/architecture/NEXUSAI_SEARCH_ARCHITECTURE.md` for complete architecture details, design philosophy, and future enhancements.

---

## 15. Development & Contributing

- **Structure:** `apps/{web,api,worker}` (TS), `packages/*` (shared cores), `packages/ai-core/` (models, data, ml-service, evaluation, tests), `docs/` (architecture, audits, notebooks).
- **Conventions:** TypeScript strict; Python 3.11+; tests are standalone runnable scripts (`test_*.py` print PASS/FAIL); commits use conventional prefixes (`feat|fix|docs`).
- **Adding a model:** create `models/nexusai_core_0X/config/model_config.py`, register in `model_registry.py` `MODEL_DEFS` with checkpoint path + SHA-256 + `expected_params`, add router mapping if specialized.
- **Adding benchmarks:** extend `PROMPT_MATRIX` in `verify_four_core_generation.py` or add cases to `four_core_test_suite.py`.
- **Safety:** no `git add -A`; no secrets; no checkpoint overwrites; run `pnpm check` + Python test scripts before PR.

---

## 16. Known Limitations

_Verified 2026-11-18 — do not read this as marketing._

| Limitation                      | Evidence                                                                               |
| ------------------------------- | -------------------------------------------------------------------------------------- |
| No working conversational model | core-01 38/56 non-empty, English word-salad; 18 immediate-EOS                          |
| Core-02 template collapse       | identical `1. Boil water.`-style outputs across all 24 prompts                         |
| Core-03 unreliable math         | 8/87 = 9.2% held-out numeric accuracy; bare numbers for any input                      |
| Core-04 narrow memorization     | fluent but prompt-insensitive; 318-record KB only                                      |
| Banglish fragmentation          | tokenizer audit: 0.41 tok/char, `Programming`→`Pro gr am ming`                         |
| CPU-only, no KV cache           | ~0.1–1.2 s/gen; O(n²) context cost                                                     |
| Single-turn inference           | no multi-turn state in generation path                                                 |
| Dataset defects                 | core02 60% / core03 18% exact-duplicate train records                                  |
| V5 absent                       | Core-05 training BLOCKED until V5 built                                                |
| App tests need env              | **RESOLVED** — `vitest.config.ts` provides isolated test env; suite is 203/203 passing |

---

## 17. Roadmap

- [x] Four-core registry, router, strict loading, neural-only mode
- [x] Stage-1/2 forensic audit + three defect repairs (F2/F3/Q4)
- [x] Reproducible verification suites + regression tests
- [x] Full-stack stabilization: CSRF fix, bounded ML context, provenance truthfulness, session-preservation on transient failures, chat timeout/cancel handling
- [x] Neural output guard hardening: Bengali letter-ratio language check + English wrong-language/low-relevance rejection → honest fallback
- [x] Git LFS delivery of all five registered cores (clone-retrievable checkpoints)
- [x] 203/203 Vitest + 44/44 + 13/13 Python stabilization suites green
- [x] Unified conversation engine implementation (conversation-engine-impl.ts - local only)
- [x] Audio pipeline implementation (microphone capture/playback - local only)
- [x] 2050 Universe visual renderer (Canvas 2D - local only)
- [ ] Dataset V5 construction _(next authorized mission)_
- [ ] Core-01 Run4/Run5 SFT for chat-capable generation
- [ ] Core-02/03/04 retraining on deduplicated data
- [ ] KV-cache decoding + quantized CPU inference
- [ ] Core-05 implementation + staged training
- [ ] ASR model training (BLOCKED - requires 32GB RAM + RTX 3080 GPU)
- [ ] TTS model training (BLOCKED - requires 32GB RAM + RTX 3080 GPU)
- [ ] Live voice ASR/TTS integration (BLOCKED - requires hardware upgrade)
- [ ] Frontend integration verification (BLOCKED - requires authenticated browser session)
- [ ] Multi-turn context, reasoning, self-correction
- [ ] Consent-based memory runtime, voice, agents, public API

---

## 18. Future Architecture Roadmap

NexusAI is designed for long-term evolution: **build the architecture once, then improve and replace models without rebuilding the entire system.**

### Multi-Model Architecture

**Current Foundation (VERIFIED):**

- Model registry with SHA-256 validation (`model_registry.py`)
- Language detection and intent routing (`model_router.py`)
- Specialist routing (Core-02 reasoning, Core-03 math, Core-04 knowledge)
- Fallback mechanism (Core-01 primary, Medium legacy)

**Implemented (INTERFACES ONLY):**

- Standardized model interface (`packages/ai-core/model-interface/model-interface.ts`)
- Model capability types (ModelCapabilities, ResourceRequirements)
- Generation options and result types
- Model metadata interface

**Planned Enhancements (BLOCKED by hardware):**

- Dynamic model loading/unloading (lazy loading, resource-aware)
- Capability-based routing (task → capability → model)
- Multi-level fallback chain (specialist → primary → generic → legacy)
- Future model families (Nexus 1-4 conceptual planning)

**Key Principle:** Adding NexusAI Model 2, 3, 4, or later models must not require rebuilding the Live Chat or Voice interface.

### Unified Conversation Engine

**Current State (PARTIALLY VERIFIED):**

- ConversationContext.tsx (React context)
- ConversationManager (TypeScript)
- Database-based conversation storage (Neon PostgreSQL)
- In-memory context for session-only history

**Implemented (INTERFACES ONLY):**

- Unified conversation engine interface (`packages/ai-core/conversation-engine/conversation-engine.ts`)
- UnifiedConversationEngine interface
- ConversationContext and ConversationMessage types
- GenerationRequest and GenerationResponse types
- Support for both text and voice input types

**Planned Implementation (BLOCKED by hardware):**

- Actual unified engine implementation
- Persistent context across sessions (database migration to local)
- Streaming response support
- ASR integration
- TTS integration
- No duplicate conversation systems

**Flow:** Text/ASR → Unified Engine → Model Router → Neural Model → Text/TTS Response

### Live Voice Architecture

**Current Status (VERIFIED NOT EXISTENT):**

- No ASR model
- No TTS model
- No audio processing components

**Implemented (INTERFACES ONLY):**

- Voice interface types (`packages/ai-core/voice-interface/voice-interface.ts`)
- NexusAIASR interface (independent ASR model interface)
- NexusAITTS interface (independent TTS model interface)
- VoiceSessionManager interface
- VoiceProfile types (multiple voice support)
- VoiceState types (IDLE, LISTENING, THINKING, SPEAKING, INTERRUPTED, ERROR)

**Planned Pipeline (BLOCKED by hardware - requires 32GB RAM + RTX 3080 GPU):**

```
Microphone → Audio Input → ASR → Text → NexusAI Conversation Engine
→ Model Router → Generated Response → TTS → Speaker
```

**Independent Development (NON-NEGOTIABLE):**

- No external ASR APIs (Google, OpenAI, etc.)
- No external TTS APIs (ElevenLabs, etc.)
- No cloud speech services
- NexusAI-owned models only
- Local inference

**Phases:**

1. ASR research and prototype (CTC-based, ~50M params)
2. TTS research and prototype (Tacotron 2, ~50M params)
3. Audio processing engine (VAD, segmentation, streaming)
4. Voice session manager
5. Live voice integration (Homepage + Chat)

**Hardware Requirements:** 32GB RAM, RTX 3080 GPU, 200GB storage (not feasible on current 8GB RAM)

### Multiple Voice System

**Planned Capabilities:**

- Multiple voice profiles (Bengali, English, bilingual)
- Voice selection in Settings
- Speaking speed and pitch adjustment
- Future custom voice creation (with consent)

**Architecture:**

- Voice profile registry (independent of reasoning model)
- TTS model separate from Core models
- Changing TTS model does not require Core replacement

### 2050-Style UI Architecture

**Current Status (VERIFIED NOT EXISTENT):**

- No visual components
- No animation system
- No 2050 Universe renderer

**Implemented (INTERFACES ONLY):**

- Visual interface types (`packages/ai-core/visual-interface/visual-interface.ts`)
- VisualStateController interface
- VisualState types (IDLE, LISTENING, THINKING, SPEAKING, INTERRUPTION)
- QualityLevel types (LOW, MEDIUM, HIGH)
- Quality presets for different hardware
- Galaxy, Particle, and Sphere configuration types

**Planned Visual Experience (BLOCKED by hardware constraints):**

- Futuristic cosmic environment
- Central energy sphere
- Thousands of rotating galaxies (GPU instancing)
- Particle layers with nebula lighting
- Five animation states (IDLE, LISTENING, THINKING, SPEAKING, INTERRUPTION)
- Audio-reactive visual effects

**Technology:** WebGL + Three.js (primary), Canvas 2D (fallback)
**Adaptive Quality:** Low/Medium/High levels for different hardware
**Performance Priority:** Audio processing and AI inference over decorative rendering

### Implementation Phases

**Phase 0: Stabilization** (1-2 weeks)

- Verify Homepage, Chat, New Chat functionality
- Storage cleanup (20GB free)
- Browser verification

**Phase 1: Multi-Model Foundation** (4-6 weeks)

- Standardized model interface
- Dynamic loading/unloading
- Capability-based routing

**Phase 2: Unified Conversation Engine** (4-6 weeks)

- Unified text+voice engine
- Persistent context
- Cancellation support

**Phase 3: Model Improvements** (8-12 weeks, requires hardware upgrade)

- Core-01 Run4/Run5 SFT
- Core-02/03/04 retraining
- Dataset V5 construction
- Core-05 implementation

**Phase 4: ASR Research & Prototype** (8-12 weeks, requires 32GB RAM + RTX 3080)

- ASR architecture research
- Dataset acquisition (500-1000 hours speech)
- ASR prototype (CTC-based)

**Phase 5: TTS Research & Prototype** (8-12 weeks, requires 32GB RAM + RTX 3080)

- TTS architecture research
- Dataset acquisition (20-50 hours speech)
- TTS prototype (Tacotron 2)

**Phase 6: Live Voice Integration** (6-8 weeks)

- Audio processing engine
- Voice session manager
- ASR/TTS integration

**Phase 7: Voice Profile System** (4-6 weeks)

- Voice profile registry
- Predefined voices
- Settings UI

**Phase 8: 2050 Universe Visuals** (6-8 weeks)

- Universe renderer (Three.js)
- Five animation states
- Audio-visual reactivity

**Phase 9: Testing & Validation** (4-6 weeks)

- Performance benchmarks
- Security audit
- Browser compatibility

**Total Timeline:** 40-60 weeks (10-15 months) with parallelization
**Hardware Upgrade Required:** 32GB RAM + RTX 3080 GPU (~$850-1100) for Phases 3-5

**Full Audit:** `docs/architecture/audits/NEXUSAI_FUTURE_READY_MULTI_MODEL_ARCHITECTURE_AUDIT.md`

---

## 19. Documentation Index

- `docs/architecture/audits/NEXUSAI_FOUR_CORE_COMPLETE_FORENSIC_AUDIT.md`
- `docs/architecture/audits/NEXUSAI_STAGE1_FOUR_CORE_GENERATION_VERIFICATION.md`
- `docs/architecture/audits/NEXUSAI_STAGE2_ROOT_CAUSE_DIAGNOSIS.md`
- `docs/architecture/audits/NEXUSAI_FOUR_CORE_REPAIR_REPORT.md`
- `docs/architecture/audits/NEXUSAI_FOUR_CORE_TEST_AND_BENCHMARK_REPORT.md`
- `docs/architecture/audits/NEXUSAI_FOUR_CORE_CHECKPOINT_AND_MODEL_INVENTORY.md`
- `docs/architecture/audits/NEXUSAI_FINAL_COMPREHENSIVE_STABILIZATION_AND_AI_BRAIN_FORENSIC_REPORT.md`
- `docs/architecture/audits/NEXUSAI_FINAL_ISSUE_RESOLUTION_AND_GITHUB_DELIVERY_REPORT.md`
- `docs/architecture/audits/NEXUSAI_COMPLETE_GITHUB_BACKUP_AND_DOCUMENTATION_DELIVERY_REPORT.md`
- `docs/architecture/audits/NEXUSAI_FUTURE_READY_MULTI_MODEL_ARCHITECTURE_AUDIT.md` — Multi-model, live voice, 2050 UI blueprint
- `docs/architecture/audits/NEXUSAI_LOCAL_FIRST_INDEPENDENT_AI_BRAIN_FORENSIC_AUDIT.md` — Local hardware audit and feasibility
- `docs/architecture/audits/NEXUSAI_LIVE_VOICE_2050_UNIVERSE_FINAL_FORENSIC_REPORT.md` — Voice and visual architecture
- `docs/architecture/audits/NEXUSAI_FOUR_CORE_CAPABILITY_FORENSIC_AUDIT.md` — Core-01 through Core-04 capabilities
- `docs/architecture/voice/NEXUSAI_LIVE_VOICE_MASTER_ARCHITECTURE.md` — Live voice system architecture
- `docs/architecture/voice/NEXUSAI_INDEPENDENT_SPEECH_MODEL_STRATEGY.md` — ASR/TTS development strategy
- `docs/architecture/voice/NEXUSAI_2050_UNIVERSE_VISUAL_ARCHITECTURE.md` — 2050 visual experience
- `docs/architecture/voice/NEXUSAI_LIVE_VOICE_SECURITY_AND_PRIVACY.md` — Voice security and privacy
- `docs/architecture/voice/NEXUSAI_LIVE_VOICE_DEVELOPMENT_ROADMAP.md` — Voice development roadmap
- `docs/architecture/voice/NEXUSAI_LIVE_VOICE_ARCHITECTURE_DECISIONS.md` — Voice architecture decisions
- `docs/architecture/voice/NEXUSAI_LIVE_VOICE_HARDWARE_AND_COMPUTE_PLAN.md` — Hardware requirements
- `docs/architecture/voice/NEXUSAI_LIVE_VOICE_TESTING_AND_ACCEPTANCE_PLAN.md` — Testing and acceptance
- `docs/roadmap/NEXUSAI_DEVELOPMENT_ROADMAP.md`
- `docs/security/GITHUB_BACKUP_AND_SECRET_POLICY.md`
- `docs/development/AGENT_RECOVERY_CHECKLIST.md`
- `docs/architecture/NEXUSAI_FOUR_CORE_SYSTEM_ARCHITECTURE.md`
- `docs/architecture/NEXUSAI_FOUR_CORE_OPERATIONS_AND_INFERENCE.md`
- `docs/architecture/NEXUSAI_FOUR_CORE_RELEASE_REPORT.md`
- `docs/architecture/future/NEXUSAI_RECOMMENDED_TECHNOLOGY_STACK.md`
- `docs/architecture/future/NEXUSAI_CORE05_*` (7 Core-05 planning docs)
- `docs/BANGLA_DEVELOPMENT_GUIDE.md` — Bengali developer guide
- `eval_reports/` — machine-readable benchmark JSONs

---

## 20. License & Credits

No `LICENSE` file exists in the repository — **no license is currently declared**; all rights remain with the project owner pending an explicit license decision. All architecture diagrams in this README were created for the NexusAI project. Third-party components (PyTorch, FastAPI, Next.js, SentencePiece, etc.) remain under their respective licenses.

---

## বাংলায় সংক্ষিপ্ত পরিচিতি (Bengali Overview)

**NexusAI** হলো একটি সম্পূর্ণ স্বদেশীয় AI প্রকল্প — এর নিজস্ব model, নিজের trained weights, নিজের tokenizer এবং নিজের inference engine আছে। এটি কোনো বাইরের AI API (যেমন OpenAI বা Gemini) ব্যবহার করে না — সব intelligent text 우리 model-ই generate করে।

**বর্তমান অবস্থা (সৎ মূল্যায়ন):**

- চারটি model core (Core-01 থেকে Core-04)적으로 কাজ করে — checkpoint load হয়, neural text generate হয়।
- তবে এখনো কোনো model-ই ভালো conversational partner নয়: Core-01 undertrained, Core-02 template_bound, Core-03-এর math accuracy মাত্র ~৯%, Core-04 মাত্র ছোট knowledge base মনে রাখে।
- পরের ধাপ: Dataset V5 তৈরি → Core-01-কে SFT করা → ধীরে ধীরে capability বাড়ানো।

বিস্তারিত বাংলা গাইড: `docs/BANGLA_DEVELOPMENT_GUIDE.md`

---

## 21. Current Verified Engineering Status (2026-11-22)

Latest forensic verification — details in [`docs/architecture/audits/NEXUSAI_FINAL_COMPREHENSIVE_ENGINEERING_REPORT.md`](docs/architecture/audits/NEXUSAI_FINAL_COMPREHENSIVE_ENGINEERING_REPORT.md).

### Verified working (browser + API tested)
- Homepage → Chat one-click submission (guest + auth, EN/BN, mobile).
- Auth session persistence across refresh/navigation; guest isolation; account-scoped conversations.
- History: Resume, Pin, Unpin, Rename, Share (token URL), Delete — all persist after refresh.
- Voice/Orbit: activation sound, browser-native ASR/TTS, mic/speaker mute, interrupt, full resource cleanup.
- Production build + TypeScript checks pass.

### Honest limitations
- **Neural quality:** Core-01 generates but output is mostly rejected → deterministic/fallback responses dominate. This is a model-maturity limitation, not a routing bug.
- **Voice:** uses browser-native speech services (vendor-dependent), not NexusAI-trained ASR/TTS. Real-device accuracy unverified.
- **Migration runner:** migration 020 references `nexus.file_metadata` (defined only in `COMPLETE_SCHEMA.sql`) → runner stops; needs owner-approved schema fix.
- **Disk:** ~4.4 GB free on C: — insufficient for local training; use planned cloud environment.

### Status labels
| Area | Status |
|---|---|
| App runtime / build | ✅ Verified |
| Auth & conversations | ✅ Verified |
| Voice (browser-native) | ⚠️ Partial — real-device untested |
| Neural generation quality | ⚠️ Experimental — fallback-dominated |
| Migration runner | ❌ Blocked by 020 (documented) |
| Training | ⛔ Not started |

**GitHub push: pending owner approval — not performed by the agent.**
