<div align="center">

# NexusAI

### An independent, locally executed AI system

_Own weights. Own code. Own data. No external AI inference APIs._

**Creator:** HASIBUL ONLY
**Repository:** https://github.com/mrhasibuldev/ai-breand
**Status:** Runtime verified locally; conversational quality remains limited

</div>

---

## Table of Contents

- [Introduction](#introduction)
- [Project Identity](#project-identity)
- [System Architecture](#system-architecture)
- [Four-Core Model System](#four-core-model-system)
- [Model Responsibilities](#model-responsibilities)
- [Frontend](#frontend)
- [Backend API](#backend-api)
- [ML Service](#ml-service)
- [Stage C7](#stage-c7)
- [Memory and Context](#memory-and-context)
- [Retrieval and Grounding](#retrieval-and-grounding)
- [Agents and Skills](#agents-and-skills)
- [Request and Data Flow](#request-and-data-flow)
- [Native Inference Lifecycle](#native-inference-lifecycle)
- [Directory Structure](#directory-structure)
- [Installation](#installation)
- [Environment Configuration](#environment-configuration)
- [Startup](#startup)
- [Development](#development)
- [Testing](#testing)
- [Security](#security)
- [Implementation Status](#implementation-status)
- [Known Limitations](#known-limitations)
- [Roadmap](#roadmap)
- [Documentation](#documentation)
- [License and Attribution](#license-and-attribution)

---

## Introduction

NexusAI is a full-stack monorepo for a locally executed AI system. It contains its own
decoder-only Transformer implementations, model registry, tokenizer, checkpoints, training
and evaluation code, a FastAPI inference service, a Fastify API, a Next.js web client, a
Stage C7 orchestration service, and supporting packages for memory, retrieval, skills,
agents, auth, storage and database access.

The project does not call OpenAI, Anthropic, Google or any other external inference API in
its answer path. Generated text comes from local PyTorch checkpoints loaded from this
repository. When a model produces no usable text, the runtime reports a generation failure
instead of fabricating an answer.

Conversational quality is currently limited: the four cores are small CPU models trained on
small corpora. The architecture and runtime are functional; the models are not yet
general-purpose assistants.

---

## Project Identity

- **Independent execution:** all neural generation uses NexusAI checkpoints and NexusAI code.
- **Honest provenance:** responses carry model id, checkpoint hash and generation metadata.
- **Explicit failure:** empty or failed generation is surfaced as an error, never replaced by
  a canned assistant message.
- **Explicit model selection:** a requested `model_id` is honored and routed directly to that
  model instead of being overridden by automatic routing.
- **Preservation:** checkpoints, tokenizers and historical architecture documents are treated
  as immutable engineering evidence.

See the architecture index at
[NEXUSAI_ARCHITECTURE/ARCHITECTURE_INDEX.md](NEXUSAI_ARCHITECTURE/ARCHITECTURE_INDEX.md) and the
long-term identity requirements recorded in [NEXUSAI_ARCHITECTURE/](NEXUSAI_ARCHITECTURE/).

---

## System Architecture

```mermaid
flowchart TB
    subgraph Client
        W["Next.js Web<br/>port 3000"]
    end

    subgraph Node["Node.js runtime"]
        A["Fastify API<br/>port 4000"]
        WK["Worker<br/>background jobs"]
    end

    subgraph Python["Python runtime"]
        ML["ML Service (FastAPI)<br/>port 8000"]
        C7["Stage C7 API (FastAPI)<br/>port 8003"]
    end

    subgraph Assets["Local native assets"]
        REG["Model registry<br/>SHA-256 validation"]
        CKPT[("Checkpoints<br/>PyTorch .pt")]
        TOK["SentencePiece BPE 8K"]
        DATA[("Training and evaluation data")]
    end

    subgraph Infra["Infrastructure"]
        DB[("PostgreSQL<br/>schema and migrations")]
        FS[("Object storage<br/>optional")]
    end

    W -->|"HTTP /api/v1"| A
    A -->|"authenticated Auto"| C7
    A -->|"guest or explicit model"| ML
    A --> DB
    A --> FS
    WK --> DB
    ML --> REG
    C7 --> REG
    REG --> CKPT
    REG --> TOK
    ML --> TOK
    C7 --> TOK
    ML --> DATA
```

The API intentionally has two native paths:

- **Guest requests and explicit `model_id` selections** go directly to the ML service on
  port 8000, which performs language/intent routing unless a model was explicitly selected.
- **Authenticated automatic requests** first try Stage C7 on port 8003 (Central Brain
  orchestration); if C7 is unavailable, the API falls back to the ML service.

Both paths terminate in local PyTorch checkpoints. No external model API is involved.

---

## Four-Core Model System

The repository registers six models. Four are the primary cores used for conversation,
one is a legacy fallback, and one is a pretraining-only research candidate.

| Registry id | Display name | Role | Declared parameters | Checkpoint |
|---|---|---|---|---|
| `nexus-core-01` | Core-01 | General/base SFT | ~8.84M | `checkpoints_core01_run3/checkpoint_final.pt` |
| `nexus-core-02` | Core-02 | Reasoning SFT | ~20.35M | `checkpoints_core02_sft_v2/checkpoint_final.pt` |
| `nexus-core-03` | Core-03 | Mathematics SFT | ~8.84M | `checkpoints_core03_sft_v2/checkpoint_final.pt` |
| `nexus-core-04` | Core-04 | Knowledge SFT | ~33.42M | `checkpoints_core04_sft_v3/checkpoint_final.pt` |
| `nexus-medium` | MediumTransformer | Legacy fallback | ~2.45M | `checkpoints_medium/final_model.pt` |
| `nexus-core-01-34m` | Core-01-34M | Pretraining candidate | ~34.54M | `checkpoints_core01_34m/checkpoint_maxsteps_34M.pt` |

Core-01, Core-02, Core-03 and Core-04 share the 8,000-token SentencePiece BPE tokenizer at
`packages/ai-core/data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model`.

**Model asset note.** The four core checkpoints (`nexus-core-01` through `nexus-core-04`) are
stored in Git LFS and are fetched with `git lfs pull`. `nexus-medium` is a regular tracked
29.5 MB file. The `nexus-core-01-34m` checkpoint is 415 MB, which exceeds GitHub's 100 MB
per-file limit; it is intentionally excluded from the public repository by the `*.pt` ignore
rule and exists only in the owner's local workspace. Its expected SHA-256 is recorded in the
model registry and verification reports.

**Local-only training assets.** These paths are deliberately not published because they
exceed GitHub limits or are generated/local data: the Run4 corpus
`packages/ai-core/data/phase2/run4_corpus/corpus_train.jsonl` (385 MB), the raw and cleaned
Bangla collections under `packages/ai-core/data/raw_bangla/` and
`packages/ai-core/data/cleaned_bangla/`, the multilingual core-01 checkpoints, `backups/`,
and `test-results/`. They remain on the owner's disk and are listed in `.gitignore`; a fresh
clone can run guest chat with the four LFS core checkpoints but cannot reproduce training
without restoring these files locally.

```mermaid
flowchart LR
    Q["User message"] --> CLS{"Language and intent<br/>classifier"}
    CLS -->|"MATH"| C3["Core-03<br/>mathematics"]
    CLS -->|"KNOWLEDGE"| C4["Core-04<br/>knowledge"]
    CLS -->|"REASONING"| C2["Core-02<br/>reasoning"]
    CLS -->|"default"| C1["Core-01<br/>general"]
    CLS -->|"fallback"| MD["Medium<br/>legacy"]

    C1 --> T["Shared transformer runtime"]
    C2 --> T
    C3 --> T
    C4 --> T
    MD --> T

    T --> TK["Shared BPE 8K tokenizer"]
    T --> REG["Registry validation<br/>size + SHA-256"]
    REG --> OUT["Generated text + provenance"]

    SEL["Explicit model_id"] -.->|"bypasses classifier"| C1
    SEL -.-> C2
    SEL -.-> C3
    SEL -.-> C4
```

Explicit selection is a hard routing decision. The API checks `model_id` first and sends the
request to the ML service without attempting C7 or automatic intent routing.

---

## Model Responsibilities

| Model | Intended responsibility | Current quality |
|---|---|---|
| Core-01 | General conversation and default responses | Very small SFT model; often short or weak outputs |
| Core-02 | Reasoning prompts | Template collapse observed on repeated prompts |
| Core-03 | Arithmetic and numeric answers | Emits short numeric strings; limited accuracy |
| Core-04 | Knowledge-oriented prompts | More fluent, but narrow knowledge and weak prompt sensitivity |
| MediumTransformer | Legacy emergency fallback | Unreliable; kept for compatibility |
| Core-01-34M | Research candidate | Pretraining-only; not a chat model |

These limitations are measured and documented, not hidden. Benchmark and quality evidence
lives under [eval_reports/](eval_reports/), [packages/ai-core/eval_reports/](packages/ai-core/eval_reports/)
and [NEXUSAI_ARCHITECTURE/FINAL_REPORT/](NEXUSAI_ARCHITECTURE/FINAL_REPORT/).

---

## Frontend

The web client is a Next.js 15 App Router application in [apps/web](apps/web).

- Chat interface with conversation sidebar and message history
- Model selector populated from the ML registry (`GET /model/list`)
- Guest mode plus authenticated mode
- Upload and collection surfaces
- Model Lab page for inspection
- Explicit native-failure state: a generation error is rendered as an error, not as an AI answer

Frontend requests go to the Fastify API, not directly to Python services.

---

## Backend API

The API is a Fastify 5 application in [apps/api](apps/api). Default port: **4000**.

Representative endpoints:

| Area | Endpoint |
|---|---|
| Chat | `POST /api/v1/ai/chat` |
| AI health | `GET /api/v1/ai/health` |
| Auth | `POST /api/v1/auth/register`, `/login`, `/logout`, `GET /session` |
| Conversations | `GET/POST/DELETE /api/v1/conversations...` |
| Profile and goals | `GET/POST /api/v1/me/...` |
| API keys | `GET/POST/DELETE /api/v1/keys...` |
| Collections and uploads | `/api/v1/collection...` |
| Health | `GET /health/live`, `GET /health/ready` |

Relevant behavior in the chat route:

- CSRF-style origin checks reject state-changing requests without a trusted
  `Origin`/`Referer`, with a localhost development exception.
- Guest requests bypass Stage C7 and use the ML service.
- Explicit `model_id` requests bypass C7 and use the selected core.
- Authenticated automatic requests can use C7 and fall back to ML.

```mermaid
sequenceDiagram
    participant U as Browser
    participant W as Next.js Web (3000)
    participant A as Fastify API (4000)
    participant C as Stage C7 (8003)
    participant M as ML Service (8000)
    participant R as Model Registry
    participant P as PyTorch Checkpoint

    U->>W: Submit message
    W->>A: POST /api/v1/ai/chat
    A->>A: Validate origin, session, model_id
    alt Explicit model or guest
        A->>M: POST /orchestrate
    else Authenticated Auto
        A->>C: POST /tasks (HMAC signed)
        alt C7 unavailable or rejects
            A->>M: POST /orchestrate
        end
    end
    M->>R: Resolve model and verify asset
    R->>P: Strict load + SHA-256 check
    P-->>M: Logits
    M-->>A: Text, model id, provenance
    A-->>W: JSON response
    W-->>U: Render answer or explicit failure
```

---

## ML Service

The ML service is a FastAPI application in
[packages/ai-core/ml-service](packages/ai-core/ml-service). Default port: **8000**.

Key endpoints:

| Endpoint | Purpose |
|---|---|
| `GET /health` | Service and model-registry health |
| `GET /model/list` | Registry models including `id` |
| `GET /model/status` | Load status and provenance |
| `POST /inference` | Direct single-model inference |
| `POST /orchestrate` | Routing, retrieval, memory context and generation |
| `GET /metrics` | Inference counters |
| `POST /eval/run`, `GET /eval/reports` | Evaluation hooks |
| `GET /pipeline/status`, `POST /pipeline/run` | Data pipeline status |

The service loads the shared retrieval index lazily when a request is classified as needing
search. If retrieval finds nothing, the model still answers without retrieved context, and
the trace records zero retrieval hits.

---

## Stage C7

Stage C7 is a FastAPI service in
[packages/ai-core/api/stage_c7_api.py](packages/ai-core/api/stage_c7_api.py). Default port:
**8003**.

- Signed-request authentication using HMAC shared secret and UUID account ids
- Task planning and native inference through `CentralBrain`
- Skills and agents metadata endpoints
- Approval endpoints
- Health endpoint at `GET /health`

The Node API only calls C7 for authenticated automatic chat. Guest ids are not UUIDs, so
they intentionally do not enter the C7 path.

---

## Memory and Context

Memory exists at several layers and is partially implemented:

- **API conversation storage:** authenticated conversations and messages are persisted
  through the database packages.
- **ML session context:** the ML service keeps a bounded in-memory conversation store keyed by
  session, used to build the next prompt.
- **Request memory:** the orchestration request accepts a `memory` list used as prompt context.
- **Memory package:** [packages/memory-core](packages/memory-core) and
  [packages/ai-core/memory](packages/ai-core/memory) define service interfaces and stores.

```mermaid
flowchart LR
    MSG["New user message"] --> SESS["Session lookup"]
    SESS --> STORE[("Bounded in-memory<br/>conversation store")]
    STORE --> CTX["Recent context assembly"]
    MSG --> MEM["Request memory list"]
    MEM --> CTX
    CTX --> PROMPT["Prompt construction"]
    PROMPT --> MODEL["Native model"]
    MODEL --> RESP["Response"]
    RESP --> STORE
    AUTH["Authenticated user"] --> DB[("PostgreSQL<br/>conversations and messages")]
    DB --> CTX
```

The long-term ten-category memory taxonomy is a design target, not a completed subsystem.

---

## Retrieval and Grounding

The current grounding path uses the simple retrieval system in
[packages/ai-core/knowledge/store/simple_retrieval.py](packages/ai-core/knowledge/store/simple_retrieval.py).

```mermaid
flowchart TD
    Q["User question"] --> AN{"requires_search?"}
    AN -->|"no"| GEN["Native model generation"]
    AN -->|"yes"| LOAD["Lazy-load search index"]
    LOAD --> SEARCH["Local retrieval"]
    SEARCH --> HITS{"Any hits?"}
    HITS -->|"yes"| FMT["Format up to 3 hits<br/>300 chars each"]
    HITS -->|"no"| GEN
    FMT --> PROMPT["Prepend context to prompt"]
    PROMPT --> GEN
    GEN --> OUT["Native answer + trace<br/>retrieval_used, result count"]
```

Retrieved text is context for the native model, not a substitute answer. The model still
generates every returned sentence.

---

## Agents and Skills

The repository contains registries and implementations for skills and agents:

- [packages/ai-core/skills](packages/ai-core/skills): conversation, mathematics, reasoning,
  planning, summarization, code, file, document and knowledge-retrieval skills.
- [packages/ai-core/agents](packages/ai-core/agents): research, reasoning, planning,
  mathematics, programming, knowledge, document and system-operations agents.

C7 exposes skill and agent metadata and task endpoints. A fully autonomous multi-agent
execution loop is not implemented; the current system is orchestration plus local model
inference.

---

## Request and Data Flow

1. The browser posts a message to the Fastify API.
2. The API validates origin, session and optional `model_id`.
3. Guest or explicit-model requests go to ML `/orchestrate`; authenticated automatic
   requests try C7 `/tasks` first.
4. The ML service analyzes language and intent, optionally retrieves local context, and
   selects a model (unless a model was explicitly requested).
5. The registry validates the checkpoint path and expected size, then performs a strict
   load and records the checkpoint hash.
6. The tokenizer encodes the prompt; the Transformer decodes tokens until EOS or the token
   limit.
7. The service returns text, model id, routing trace and provenance.
8. The API stores the exchange for authenticated users and returns the response.
9. The web client renders the text, or an explicit native-generation failure.

---

## Native Inference Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Requested
    Requested --> Validated: registry lookup
    Validated --> Loaded: strict load + SHA-256
    Loaded --> Encoded: tokenizer
    Encoded --> Generating: CPU forward pass
    Generating --> Generating: next token
    Generating --> Completed: EOS or token limit
    Generating --> Failed: empty output or error
    Completed --> [*]
    Failed --> [*]
    Validated --> Failed: missing or corrupt checkpoint
```

Deterministic decoding (`do_sample=false`) is used for the SFT chat path, so identical
prompts produce identical outputs unless context changes. CPU inference is the supported
runtime; KV-cache decoding is not implemented.

---

## Directory Structure

```mermaid
flowchart TB
    ROOT["ai-breand/"]
    ROOT --> APPS["apps/"]
    APPS --> WEB["web/ — Next.js client :3000"]
    APPS --> API["api/ — Fastify API :4000"]
    APPS --> WORKER["worker/ — background jobs"]
    ROOT --> PACKAGES["packages/"]
    PACKAGES --> AICORE["ai-core/ — models, ML service, C7, training, evaluation"]
    PACKAGES --> MEM["memory-core/"]
    PACKAGES --> AUTH["auth-core/"]
    PACKAGES --> DB["database-core/ and repositories/"]
    PACKAGES --> MORE["app-core, config, contracts, domain,<br/>observability, policy, safety-core,<br/>storage-core, worker-core"]
    ROOT --> DATA["database/ — schema and migrations"]
    ROOT --> DOCS["docs/ — architecture, product, security, training"]
    ROOT --> ARCH["NEXUSAI_ARCHITECTURE/ — current architecture package"]
    ROOT --> TESTS["tests/ — Vitest and Playwright suites"]
    ROOT --> SCRIPTS["scripts/ — guardrails, database and validation scripts"]
    ROOT --> EXPORTS["exports/ — Colab/Kaggle packages and preserved metadata"]
    ROOT --> TRAINING["training/ and evaluation/"]
```

---

## Installation

Prerequisites:

- Node.js 22–24 (repository engine range: `>=22 <25`)
- pnpm 11.19.0
- Python 3.11–3.14
- PyTorch 2.x CPU build
- Git LFS (the four core-01–04 checkpoints are LFS-tracked)
- PostgreSQL for authenticated features (optional for guest chat)

```bash
git clone https://github.com/mrhasibuldev/ai-breand.git
cd ai-breand
git lfs install
git lfs pull
pnpm install
```

Python environment for the ML service:

```bash
cd packages/ai-core/ml-service
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Environment Configuration

Copy the template and fill in local values:

```bash
cp .env.example .env
```

Important variables:

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `WEB_PORT` / `API_PORT` | Web and API ports (default 3000 / 4000) |
| `API_ORIGIN` / `WEB_ORIGIN` | Origin allow-list and CSRF checks |
| `AI_SERVICE_URL` | ML service URL (default `http://127.0.0.1:8000`) |
| `PYTHON_API_URL` | Stage C7 URL (default `http://localhost:8003`) |
| `NEURAL_ONLY_CHAT` | Keeps chat on native neural generation |
| `INTERNAL_API_KEY` / `SHARED_SECRET` | Internal service authentication |

`.env` and `.env.local` are ignored by Git. They must never be committed. Use strong,
unique values outside local development.

---

## Startup

Terminal 1 — web, API and worker:

```bash
pnpm dev
```

Terminal 2 — ML service:

```bash
pnpm dev:ml
```

Terminal 3 — Stage C7:

```bash
cd packages/ai-core
python api/stage_c7_api.py
```

Health checks:

```bash
curl http://localhost:4000/health/live
curl http://localhost:8000/health
curl http://localhost:8003/health
```

Open http://localhost:3000.

The ML and C7 services load checkpoints on demand. The first request for a model can take
longer while the checkpoint is read and verified.

---

## Development

```bash
pnpm dev          # web + api + worker
pnpm dev:ml       # ML service
pnpm build        # build all workspace packages
pnpm typecheck    # TypeScript project builds and checks
pnpm lint         # ESLint
pnpm format:check # Prettier check
pnpm guardrails   # secret and architecture checks
```

Notes:

- The ML service must be started from `packages/ai-core/ml-service` for its relative imports.
- C7 must be started from `packages/ai-core` for its package imports.
- Do not modify checkpoints, tokenizer files or dataset splits without an explicit mission.

---

## Testing

```bash
pnpm test                    # Vitest unit/integration suites
pnpm test:foundation         # foundation tests
pnpm test:keyboard           # Playwright keyboard/accessibility tests
pnpm guardrails              # secret scan and architecture guard
```

Model-level verification scripts:

```bash
python packages/ai-core/evaluation/verify_four_core_generation.py
python packages/ai-core/evaluation/four_core_test_suite.py
```

Test and benchmark output is stored under `eval_reports/` and
`packages/ai-core/eval_reports/`. Results depend on the local checkpoint set and Python
environment; this README does not claim a fixed global pass count.

---

## Security

- No real `.env` file, database password, API key or private key is tracked.
- `.env`, `.env.*` (except `.env.example`), logs, local databases and large checkpoints are
  ignored.
- Internal service calls use API keys and, for C7, HMAC-signed requests with UUID account ids.
- State-changing API requests require a trusted origin.
- The API enforces session-based authentication for user data endpoints.
- Secret scanning is available through `pnpm guardrails` (`scripts/check-secrets.mjs`).

Important historical note: older commits in this repository contained database credentials
in reports and diagnostic scripts. The current working tree has been scrubbed, but Git
history cannot be rewritten under this project's release rules. **Rotate any credential that
ever appeared in this repository or its history.** The values themselves are not reproduced
in this README.

---

## Implementation Status

### Implemented and locally verified

- Monorepo install, build and startup scripts
- Four-core model registry with strict checkpoint loading and SHA-256 checks
- ML inference and orchestration endpoints
- Fastify chat API with guest, authenticated and explicit-model routing
- Next.js chat UI with model selection and explicit failure handling
- Stage C7 HMAC-authenticated task API and health endpoint
- Simple local retrieval wired into orchestration
- Checkpoint integrity and evaluation scripts

### Partially implemented

- Central Brain orchestration (planning plus native inference; not the full 17-module design)
- Memory (session context, request memory and package interfaces; not the full taxonomy)
- Agents and skills (registries and implementations exist; no autonomous multi-agent loop)
- Database-backed features (require a configured PostgreSQL instance)

### Planned or design-only

- Larger and better-trained conversational cores
- Multi-turn context and KV-cache decoding
- Quantized CPU inference
- Multimodal inputs (vision, audio, speech, video, spatial)
- Full Central Brain Layer A/B module set
- Autonomous agent workflows

### Unverified in this repository state

- Fresh-clone Git LFS download on another machine
- Live PostgreSQL migrations against a new database
- Production deployment, scaling and long-running stability

No section of this README should be read as a claim that the models are high-quality
conversational assistants. They are not, yet.

---

## Known Limitations

| Limitation | Impact |
|---|---|
| Very small models (2.5M–34.5M parameters) | Short, weak or repetitive answers |
| Small training corpora | Narrow knowledge and prompt sensitivity |
| CPU-only inference, no KV cache | Slow generation; no production throughput |
| Limited multi-turn state | Earlier context can be lost or truncated |
| Core-02 template collapse | Repeated identical answers on similar prompts |
| Core-03 weak arithmetic accuracy | Numeric answers often unreliable |
| Core-01-34M is pretraining-only | Not suitable for chat |
| Retrieval index is small | Few grounding hits; current-events questions can return none |
| Partial memory and agent systems | No long-horizon autonomy |
| Core-01-34M checkpoint is 415 MB | Exceeds GitHub's 100 MB file limit; kept local-only, not downloadable from the repository |

---

## Roadmap

1. Improve conversational quality of Core-01 with additional SFT data and evaluation.
2. Add reliable multi-turn context handling and KV-cache decoding.
3. Expand and evaluate the local retrieval index.
4. Complete Central Brain planning and tool-use modules.
5. Implement the full memory taxonomy and persistence.
6. Harden agent workflows with explicit approval gates.
7. Retrain or replace weak specialist cores on deduplicated data.
8. Add quantized CPU inference and performance benchmarks.
9. Add multimodal and voice capabilities only after text quality is acceptable.

---

## Documentation

- [NEXUSAI_ARCHITECTURE/](NEXUSAI_ARCHITECTURE/) — architecture index, diagrams, audits and
  final reports
- [NEXUSAI_ARCHITECTURE/FINAL_REPORT/NEXUSAI_DEVELOPER_ARCHITECTURE_GUIDE.md](NEXUSAI_ARCHITECTURE/FINAL_REPORT/NEXUSAI_DEVELOPER_ARCHITECTURE_GUIDE.md)
- [docs/](docs/) — product, API, database, security, training and historical documentation
- [docs/architecture/master/](docs/architecture/master/) — master architecture documents
- [NEXUSAI_ARCHITECTURE/DIAGRAMS/](NEXUSAI_ARCHITECTURE/DIAGRAMS/) — Mermaid source diagrams
- [CONTRIBUTING.md](CONTRIBUTING.md) — contribution guidelines
- [LICENSE](LICENSE) and [NOTICE](NOTICE) — licensing and attribution

---

## License and Attribution

Licensed under the Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

Original creator: **HASIBUL ONLY**. Any derivative work that includes NexusAI-originated
material must preserve attribution.

Suggested attribution:

> Based on NexusAI — Original Creator: HASIBUL ONLY.

---

**Last updated:** 2026-12-08
**Runtime status:** Local stack verified on this machine; model quality remains a work in progress.
