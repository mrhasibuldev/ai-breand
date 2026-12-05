<div align="center">

# 🧠 NexusAI

### An Independently Developed AI Brain

_Own weights. Own code. Own data. No external AI APIs._

**Creator:** Hasibul Only  
**Status:** Architecture Complete | Foundation Stable | Implementation In Progress

[![Models](https://img.shields.io/badge/models-6%20verified-blue)](https://github.com/mrhasibuldev/ai-breand)
[![Tests](https://img.shields.io/badge/tests-297%2F297%20passing-brightgreen)](https://github.com/mrhasibuldev/ai-breand)
[![License](https://img.shields.io/badge/status-experimental-orange)](https://github.com/mrhasibuldev/ai-breand)

</div>

---

## Table of Contents

- [Project Identity](#project-identity)
- [Current Status](#current-status)
- [Architecture Overview](#architecture-overview)
- [Model Catalog](#model-catalog)
- [Implementation vs Design](#implementation-vs-design)
- [Developer Onboarding](#developer-onboarding)
- [AI Agent Onboarding](#ai-agent-onboarding)
- [Documentation Navigation](#documentation-navigation)
- [Known Limitations](#known-limitations)
- [Roadmap](#roadmap)

---

## Project Identity

**NexusAI** is a full-stack application designed to become a genuinely independent artificial intelligence — an "AI Brain" owned end-to-end by the project: model architectures, weights, tokenizer, datasets, training pipeline, inference engine, and application.

### Core Principles

- **NexusAI is NOT a chatbot.** NexusAI is an independent Artificial Intelligence system designed to develop its own neural intelligence, understand information, communicate naturally, reason, make decisions, learn from experience and perform tasks autonomously.
- **No external AI inference.** No OpenAI, Anthropic, Gemini, or any third-party model API anywhere in the response path. Every neural token is produced by NexusAI's own weights running NexusAI's own code.
- **Honest labeling.** Deterministic handlers are explicitly labeled as such in routing traces — never disguised as neural output.
- **Evidence over claims.** Every capability claim links to a reproducible test, checkpoint hash, or benchmark report.
- **Ownership.** All checkpoints carry SHA-256 provenance; weights are distributed through controlled channels.

### Permanent Identity

NexusAI must remain an independent native AI Brain. See [NEXUSAI_PERMANENT_IDENTITY.md](docs/NEXUSAI_PERMANENT_IDENTITY.md) for complete architectural requirements.

---

## Current Status

### ✅ Verified Working

- **297/297 tests passing** (Vitest, foundation, keyboard, Python tests)
- **6 models with verified checkpoints** (Core-01, Core-02, Core-03, Core-04, MediumTransformer, Core-01-34M)
- **Model registry with SHA-256 validation**
- **Language→intent model routing**
- **CPU inference for all models**
- **Web app (Next.js) running on port 3000**
- **API (Fastify) running on port 4000**
- **ML Service (FastAPI) running on port 8000**
- **Database (Neon PostgreSQL) with 46 tables**
- **Authentication (JWT-based)**
- **46 database tables designed and migrated**

### ⚠️ Partially Implemented

- **Central Brain:** 1/17 modules (5.9%) - Model Routing only
- **Memory System:** 4/10 categories (40%) - Short-Term, Long-Term, User-Specific, Knowledge Repository
- **Intelligence Systems:** 2/17 (11.8%) - Language, Cognitive Reasoning
- **Conversational Quality:** No core qualifies as a working conversational model

### ❌ Not Implemented

- **Vision, Audio, Speech, Video, Spatial Intelligence** (Future design only)
- **Agent System** (Future design only)
- **Multimodal capabilities** (Future design only)
- **KV-cache decoding** (Planned)
- **Multi-turn context** (Single-turn only)

### Overall Implementation

**~37% of components verified** (Central Brain 5.9%, Memory 40%, Intelligence 11.8%)

---

## Architecture Overview

### Master System Architecture

![Master Architecture](NEXUSAI_VISUAL_ARCHITECTURE/EXPORTS/NEXUSAI_COMPLETE_MASTER_ARCHITECTURE.svg)

### Current Architecture Flow

```mermaid
flowchart TD
    U([User]) --> W["🌐 Web App<br/>Next.js · port 3000"]
    W --> A["⚡ API<br/>Fastify · port 4000"]
    A --> M["🧠 ML Service<br/>FastAPI · port 8000"]
    M --> R{"Model Router<br/>language → intent"}
    R -->|"MATH"| C3["Core-03<br/>8.8M · math"]
    R -->|"KNOWLEDGE"| C4["Core-04<br/>33.4M · knowledge"]
    R -->|"REASONING"| C2["Core-02<br/>20.3M · reasoning"]
    R -->|"default"| C1["Core-01<br/>8.8M · base"]
    R -->|"fallback"| MD["Medium<br/>2.5M · legacy"]
    C1 & C2 & C3 & C4 & MD --> T["Shared Transformer"]
    T --> TK["Tokenizer<br/>BPE 8K"]
    T --> CK[("Checkpoints<br/>SHA-256 verified")]
```

### Future Architecture (Designed)

See [NEXUSAI_VISUAL_ARCHITECTURE/](NEXUSAI_VISUAL_ARCHITECTURE/) for complete visual architecture package including:

- **Central Brain:** 17 modules in 2 layers (Layer A: Control, Layer B: Cognitive Intelligence)
- **Memory:** 10 categories (Working, Short-Term, Long-Term, Episodic, Semantic, Procedural, Task, Knowledge Repository, Multimodal, User-Specific)
- **Models:** 6 current + future expansion (Vision, Audio, Video, Spatial)
- **Intelligence:** 17 systems (Language, Reasoning, Decision, Planning, Learning, Creative, Social, etc.)
- **Agents:** 8 agent types (Research, Coding, Data Analysis, Planning, Documentation, Testing, System Admin, Multimodal)
- **Multimodal:** 5 modalities (Vision, Audio, Speech, Video, Spatial)

---

## Model Catalog

### Current Models (6 Verified)

| Model | Params | Role | Status | Quality |
|-------|--------|------|--------|---------|
| Core-01 | 8.8M | General/Base | fallback | ⚠️ Partial |
| Core-02 | 20.3M | Reasoning | specialist | ⚠️ Partial |
| Core-03 | 8.8M | Mathematics | specialist | ⚠️ Partial |
| Core-04 | 33.4M | Knowledge | specialist | ⚠️ Partial |
| MediumTransformer | 2.5M | Legacy fallback | fallback | ❌ Weak |
| Core-01-34M | 34.5M | Research candidate | candidate | 🔬 Experimental |

**Total Parameters:** 108.4M (aggregate)  
**Tokenizer:** Shared SentencePiece BPE 8K  
**Verification:** All 6 models strict-load verified with SHA-256

### Model Quality Assessment

- **Core-01:** Undertrained, English-biased, immediate-EOS on many prompts
- **Core-02:** Template collapse (~5 memorized responses), 60% train-set duplication
- **Core-03:** Emits bare numbers, 9.2% held-out numeric accuracy
- **Core-04:** Fluent but prompt-insensitive, narrow KB (318 records)
- **MediumTransformer:** Gibberish-prone, emergency fallback only
- **Core-01-34M:** Pretraining-only, requires SFT for conversational capabilities

**Important:** No core currently qualifies as a working conversational model.

### Detailed Model Catalog

See [NEXUSAI_MODEL_CATALOG.md](NEXUSAI_MODEL_CATALOG.md) for complete model specifications, checkpoint locations, SHA-256 hashes, and verification evidence.

---

## Implementation vs Design

### Component-by-Component Matrix

| Component | Current Implementation | Future Design | Gap | Next Phase |
|-----------|---------------------|---------------|-----|------------|
| Models | 6 models verified | 6 + future expansion | Minor | Phase 2 |
| Central Brain | Model routing only (1/17) | 17 modules in 2 layers | Major | Phase 5 |
| Memory | 4/10 categories | 10 categories | Major | Phase 3 |
| Intelligence | 2/17 systems | 17 systems | Major | Phase 6 |
| Multimodal | None | 5 modalities | Complete | Phase 8 |
| Agents | None | 8 agent types | Complete | Phase 4 |
| UI/UX | Basic web app | Complete mockups | Major | Phase 7 |

### Implementation Status Summary

- **Fully Implemented:** Web app, API, ML service, Database, Authentication, Model Registry, Model Router
- **Partially Implemented:** Central Brain (5.9%), Memory (40%), Intelligence (11.8%)
- **Designed Only:** Future Central Brain modules, Future Memory categories, Multimodal, Agents
- **Not Implemented:** Vision, Audio, Speech, Video, Spatial Intelligence, Agent System

See [NEXUSAI_CURRENT_PROJECT_STATUS_AUDIT.md](NEXUSAI_CURRENT_PROJECT_STATUS_AUDIT.md) for complete component inventory.

---

## Developer Onboarding

### Repository Structure

```
ai-breand/
├── apps/
│   ├── web/          # Next.js web app (port 3000)
│   ├── api/          # Fastify API (port 4000)
│   └── worker/       # Background worker
├── packages/
│   ├── ai-core/      # Models, ML service, evaluation
│   ├── app-core/     # Shared app logic
│   ├── auth-core/    # Authentication
│   ├── database-core/# Database client
│   └── ...           # 16 packages total
├── database/         # Schema and migrations
├── docs/             # Architecture documentation
├── NEXUSAI_VISUAL_ARCHITECTURE/  # Visual design assets
└── tests/            # Test suites
```

### Prerequisites

- Node.js 22–24
- pnpm 11.x
- Python 3.11–3.14
- PyTorch 2.x (CPU for inference)
- ~8 GB RAM

### Quick Start

```bash
git clone https://github.com/mrhasibuldev/ai-breand.git
cd ai-breand
git lfs install
git lfs pull
pnpm install
cd packages/ai-core/ml-service
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your values
pnpm dev      # web (3000) + api (4000) + worker
pnpm dev:ml   # ML service (8000)
```

### Testing

```bash
pnpm test                    # Vitest (203/203 passing)
pnpm test:foundation         # Foundation tests (44/44 passing)
pnpm test:keyboard           # Playwright tests
python packages/ai-core/evaluation/verify_four_core_generation.py
```

### Key Files

- **Model Registry:** `packages/ai-core/ml-service/model_registry.py`
- **Model Router:** `packages/ai-core/ml-service/model_router.py`
- **Database Schema:** `database/`
- **Architecture Docs:** `docs/`
- **Visual Architecture:** `NEXUSAI_VISUAL_ARCHITECTURE/`

### Development Rules

- No external AI APIs in core intelligence path
- Preserve all historical documents
- No checkpoint overwrites
- Run tests before committing
- No secrets in commits

---

## AI Agent Onboarding

### What NexusAI Is

NexusAI is an independent native AI Brain, not a chatbot or external AI API wrapper. Core reasoning, planning, decisions, orchestration, and final response generation must originate from NexusAI's own native models.

### What Already Exists

- 6 verified models with checkpoints
- Model registry with SHA-256 validation
- Language→intent routing
- Web app, API, ML service
- Database with 46 tables
- 297/297 tests passing

### What the Target Architecture Requires

- 17 Central Brain modules (currently 1/17)
- 10 Memory categories (currently 4/10)
- 17 Intelligence systems (currently 2/17)
- 8 Agent types (currently 0/8)
- 5 Multimodal modalities (currently 0/5)

### Source-of-Truth Files

- **Model Registry:** `packages/ai-core/ml-service/model_registry.py`
- **Architecture:** `NEXUSAI_CANONICAL_MASTER_ARCHITECTURE.md`
- **Memory:** `NEXUSAI_FINAL_MEMORY_TAXONOMY.md`
- **Central Brain:** `NEXUSAI_CENTRAL_BRAIN_LAYERED_ARCHITECTURE.md`

### What Must Never Be Modified Without Permission

- Model checkpoints
- Tokenizer files
- Database migrations (without review)
- Historical architecture documents
- Git LFS objects

### How to Inspect Before Making Changes

1. Read the relevant architecture document
2. Check the current implementation status
3. Verify dependencies
4. Run existing tests
5. Document the change

### How to Test and Report Changes

1. Run test suite (297/297 must pass)
2. Update relevant documentation
3. Create a clear commit message
4. Describe verification evidence

### How to Distinguish Implementation from Design

- **Implemented:** Has source code, tests pass, runtime verified
- **Designed:** Exists in architecture documents only
- **Future:** In roadmap, not yet designed

---

## Documentation Navigation

### Core Architecture

- [NEXUSAI_CANONICAL_MASTER_ARCHITECTURE.md](NEXUSAI_CANONICAL_MASTER_ARCHITECTURE.md) - Complete master architecture
- [NEXUSAI_CENTRAL_BRAIN_LAYERED_ARCHITECTURE.md](NEXUSAI_CENTRAL_BRAIN_LAYERED_ARCHITECTURE.md) - 17-module layered architecture
- [NEXUSAI_FINAL_MEMORY_TAXONOMY.md](NEXUSAI_FINAL_MEMORY_TAXONOMY.md) - 10-category memory system

### Status & Audits

- [NEXUSAI_CURRENT_PROJECT_STATUS_AUDIT.md](NEXUSAI_CURRENT_PROJECT_STATUS_AUDIT.md) - Current implementation status
- [NEXUSAI_MODEL_CATALOG.md](NEXUSAI_MODEL_CATALOG.md) - Complete model catalog
- [NEXUSAI_CANONICAL_ARCHITECTURE_FINAL_AUDIT_REPORT.md](NEXUSAI_CANONICAL_ARCHITECTURE_FINAL_AUDIT_REPORT.md) - Architecture audit

### Visual Architecture

- [NEXUSAI_VISUAL_ARCHITECTURE/](NEXUSAI_VISUAL_ARCHITECTURE/) - Complete visual architecture package
  - [EXPORTS/NEXUSAI_COMPLETE_MASTER_ARCHITECTURE.svg](NEXUSAI_VISUAL_ARCHITECTURE/EXPORTS/NEXUSAI_COMPLETE_MASTER_ARCHITECTURE.svg) - Master architecture
  - [EXPORTS/DATABASE_ERD.svg](NEXUSAI_VISUAL_ARCHITECTURE/EXPORTS/DATABASE_ERD.svg) - Database ERD
  - [EXPORTS/UI_MOCKUPS/](NEXUSAI_VISUAL_ARCHITECTURE/EXPORTS/UI_MOCKUPS/) - UI mockups

### Historical

- [NEXUSAI_ORIGINAL_VISION_MASTER.md](NEXUSAI_ORIGINAL_VISION_MASTER.md) - Original vision
- [NEXUSAI_COMPLETE_HISTORICAL_ARCHITECTURE.md](NEXUSAI_COMPLETE_HISTORICAL_ARCHITECTURE.md) - Historical architecture

---

## Known Limitations

| Limitation | Evidence |
|------------|----------|
| No working conversational model | Core-01 38/56 non-empty, English word-salad |
| Core-02 template collapse | Identical outputs across all 24 prompts |
| Core-03 unreliable math | 9.2% held-out numeric accuracy |
| Core-04 narrow memorization | 318-record KB only |
| CPU-only, no KV cache | ~0.1–1.2 s/gen |
| Single-turn inference | No multi-turn state |
| Dataset defects | Core-02 60%, Core-03 18% duplicates |
| Central Brain partial | 1/17 modules |
| Memory partial | 4/10 categories |

---

## Roadmap

### Completed ✅

- Four-core registry, router, strict loading
- Stage-1/2 forensic audit + defect repairs
- Reproducible verification suites
- Full-stack stabilization (297/297 tests passing)
- Git LFS delivery of all cores
- Complete visual architecture package

### In Progress 🔄

- Dataset V5 construction (next authorized mission)
- Core-01 Run4/Run5 SFT for chat-capable generation

### Planned 📋

- Core-02/03/04 retraining on deduplicated data
- KV-cache decoding + quantized CPU inference
- Core-05 implementation + staged training
- Central Brain Layer A completion (5 modules)
- Central Brain Layer B implementation (12 modules)
- Memory system completion (6 remaining categories)
- Intelligence system implementation (15 remaining systems)
- Agent System (8 agent types)
- Multimodal Intelligence (5 modalities)

### Blocked 🚫

- ASR/TTS models (requires 32GB RAM + RTX 3080 GPU)
- Live voice integration (requires hardware upgrade)
- Multi-turn context (requires Central Brain completion)

---

## License & Credits

**Creator:** Hasibul Only  
**Project:** NexusAI - Independent Native AI Brain  
**License:** See LICENSE file

---

**Last Updated:** 2026-12-06  
**Documentation Version:** 1.0  
**Status:** Architecture Complete | Foundation Stable | Implementation In Progress

---

## License

**License:** Apache License 2.0  
**Original Creator:** HASIBUL ONLY  
**Original Project:** NexusAI  
**Repository:** https://github.com/mrhasibuldev/ai-breand

### Attribution Requirement

Any derivative work that includes NexusAI-originated material must preserve original attribution.

**Suggested attribution:**
"Based on NexusAI — Original Creator: HASIBUL ONLY."

See [LICENSE](LICENSE) for the full license text and [NOTICE](NOTICE) for attribution details.

See [NEXUSAI_LICENSE_AND_ATTRIBUTION.md](NEXUSAI_LICENSE_AND_ATTRIBUTION.md) for complete license and attribution guide.

---

## Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## Documentation Index

### Core Documentation
- [NEXUSAI_COMPLETE_SOURCE_CODE_AUDIT.md](NEXUSAI_COMPLETE_SOURCE_CODE_AUDIT.md) - Complete source code audit
- [NEXUSAI_CURRENT_PROJECT_STATUS_AUDIT.md](NEXUSAI_CURRENT_PROJECT_STATUS_AUDIT.md) - Current project status
- [NEXUSAI_MODEL_CATALOG.md](NEXUSAI_MODEL_CATALOG.md) - Complete model catalog
- [NEXUSAI_IMPLEMENTATION_VS_DESIGN_RECONCILIATION.md](NEXUSAI_IMPLEMENTATION_VS_DESIGN_RECONCILIATION.md) - Implementation vs design

### Handoff Documentation
- [NEXUSAI_DEVELOPER_HANDBOOK.md](NEXUSAI_DEVELOPER_HANDBOOK.md) - Developer onboarding guide
- [NEXUSAI_AI_AGENT_HANDBOOK.md](NEXUSAI_AI_AGENT_HANDBOOK.md) - AI agent guide
- [NEXUSAI_LICENSE_AND_ATTRIBUTION.md](NEXUSAI_LICENSE_AND_ATTRIBUTION.md) - License and attribution

### Visual Architecture
- [NEXUSAI_VISUAL_ARCHITECTURE/](NEXUSAI_VISUAL_ARCHITECTURE/) - Complete visual architecture package
  - [EXPORTS/NEXUSAI_COMPLETE_MASTER_ARCHITECTURE.svg](NEXUSAI_VISUAL_ARCHITECTURE/EXPORTS/NEXUSAI_COMPLETE_MASTER_ARCHITECTURE.svg) - Master architecture
  - [EXPORTS/DATABASE_ERD.svg](NEXUSAI_VISUAL_ARCHITECTURE/EXPORTS/DATABASE_ERD.svg) - Database ERD
  - [EXPORTS/UI_MOCKUPS/](NEXUSAI_VISUAL_ARCHITECTURE/EXPORTS/UI_MOCKUPS/) - UI mockups

### Historical Documentation
- [docs/](docs/) - Complete historical documentation
- [NEXUSAI_CANONICAL_MASTER_ARCHITECTURE.md](NEXUSAI_CANONICAL_MASTER_ARCHITECTURE.md) - Canonical architecture
- [NEXUSAI_CENTRAL_BRAIN_LAYERED_ARCHITECTURE.md](NEXUSAI_CENTRAL_BRAIN_LAYERED_ARCHITECTURE.md) - Central Brain
- [NEXUSAI_FINAL_MEMORY_TAXONOMY.md](NEXUSAI_FINAL_MEMORY_TAXONOMY.md) - Memory taxonomy

---

**Last Updated:** 2026-12-06  
**Documentation Version:** 2.0  
**Status:** Open-Source Ready | Developer Handoff Complete

