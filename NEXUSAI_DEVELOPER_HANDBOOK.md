# NexusAI — Developer Handbook

**Original Project:** NexusAI  
**Original Creator:** HASIBUL ONLY  
**Repository:** https://github.com/mrhasibuldev/ai-breand  
**License:** Apache License 2.0

---

## Table of Contents

1. [Project Purpose](#project-purpose)
2. [Repository Structure](#repository-structure)
3. [Current Implementation](#current-implementation)
4. [Architecture Boundaries](#architecture-boundaries)
5. [Package Responsibilities](#package-responsibilities)
6. [Service Communication](#service-communication)
7. [API Contracts](#api-contracts)
8. [Model Integration](#model-integration)
9. [Database Integration](#database-integration)
10. [Testing Process](#testing-process)
11. [Build Process](#build-process)
12. [Development Workflow](#development-workflow)
13. [Security Requirements](#security-requirements)
14. [Documentation Rules](#documentation-rules)
15. [Release Process](#release-process)
16. [How to Extend NexusAI](#how-to-extend-nexusai)
17. [Creating Derivative Projects](#creating-derivative-projects)
18. [Preserving Original Attribution](#preserving-original-attribution)

---

## Project Purpose

NexusAI is an independently developed AI Brain — not a chatbot or wrapper around external AI models. The objective is to create a system with native neural intelligence, reasoning, planning, decision-making, memory, knowledge, learning, and autonomous task execution.

**Core Principles:**
- Native internal model generation
- No external hosted AI inference dependency
- Internal knowledge and retrieval as contextual inputs
- Native model-generated final responses
- Source and provenance visibility
- Bengali, English, and Banglish language support
- Model-independent architecture
- CPU-first operation with optional GPU acceleration

---

## Repository Structure

```
ai-breand/
├── apps/                    # Frontend and backend applications
│   ├── web/                # Next.js web app (port 3000)
│   ├── api/                # Fastify API (port 4000)
│   └── worker/             # Background worker
├── packages/               # Shared packages
│   ├── ai-core/            # ML service, models, evaluation
│   ├── app-core/           # Shared app logic
│   ├── auth-core/          # Authentication
│   ├── database-core/      # Database client
│   ├── memory-core/        # Memory system
│   ├── observability/      # Monitoring
│   ├── safety-core/        # Safety checks
│   ├── config/             # Configuration
│   ├── contracts/          # Type contracts
│   ├── model-interface/    # Model interface
│   ├── conversation-engine/ # Conversation engine
│   ├── voice-interface/    # Voice interface
│   └── visual-interface/   # Visual interface
├── database/               # Database schema and migrations
├── docs/                   # Architecture documentation
├── tests/                  # Test suites
├── scripts/                # Utility scripts
└── configuration files
```

---

## Current Implementation

### What Works ✅

- Web app (Next.js 15, React 19)
- API service (Fastify, TypeScript)
- ML service (FastAPI, PyTorch)
- Model registry (6 models, SHA-256 validated)
- Model router (language→intent routing)
- Authentication (JWT-based)
- Database (Neon PostgreSQL, 46 tables)
- 297/297 tests passing

### What is Partially Implemented ⚠️

- Central Brain: 1/17 modules (5.9%)
- Memory: 4/10 categories (40%)
- Intelligence: 2/17 systems (11.8%)
- Model quality: No working conversational model

### What is Designed Only 📋

- Agent system (8 agent types)
- Multimodal intelligence (5 modalities)
- Advanced UI (Model Lab, Intelligence Dashboard)

### What is Not Implemented ❌

- Vision, Audio, Speech, Video, Spatial intelligence
- Agent execution
- KV-cache decoding
- Multi-turn context

---

## Architecture Boundaries

### Core Inference Path

```
User → Web App → API → ML Service → Model Registry → Model → Response
```

**Do Not Modify:**
- Model registry architecture
- Model loading logic
- Tokenizer architecture
- SHA-256 verification
- Provenance tracking

### External AI Inference

**STRICTLY PROHIBITED:**
- No OpenAI, Anthropic, Gemini, or third-party model APIs in the core intelligence path
- Every neural token must be produced by NexusAI's own weights
- Deterministic handlers must be explicitly labeled (never disguised as neural output)

---

## Package Responsibilities

### @nexusai/ai-core

**Purpose:** ML service, models, evaluation

**Key Files:**
- `ml-service/main.py` - ML service entry point
- `ml-service/model_registry.py` - Model registry with SHA-256 validation
- `ml-service/model_router.py` - Language→intent routing
- `core01/transformer.py` - Shared Transformer implementation
- `models/` - Model configurations and checkpoints

**Do Not Modify Without Review:**
- Model registry logic
- Checkpoint loading
- SHA-256 verification
- Model routing logic

### @nexusai/auth-core

**Purpose:** Authentication system

**Key Files:**
- JWT session management
- Password hashing
- User identity resolution

### @nexusai/database-core

**Purpose:** Database client

**Key Files:**
- PostgreSQL client
- Migration runner
- Connection pooling

### @nexusai/memory-core

**Purpose:** Memory system (4/10 categories implemented)

**Key Files:**
- Memory service
- Memory types

---

## Service Communication

### Port Configuration

| Service | Port | Protocol |
|---------|-----|----------|
| Web | 3000 | HTTP |
| API | 4000 | HTTP |
| ML Service | 8000 | HTTP |

### Communication Flow

1. **Web → API:** HTTP requests with authentication cookies
2. **API → ML Service:** HTTP requests with authentication headers
3. **ML Service → Models:** Direct Python function calls
4. **All Services → Database:** PostgreSQL connection

### Authentication

- JWT tokens in HTTP-only cookies
- Session management in database
- Row-level security in PostgreSQL

---

## API Contracts

### Authentication Endpoints

- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `POST /auth/logout` - User logout

### AI Endpoints

- `POST /ai/chat` - Chat endpoint
- `POST /ai/inference` - Direct inference

### Response Format

```typescript
{
  success: boolean;
  data: any;
  error?: string;
  provenance?: {
    model_id: string;
    checkpoint: string;
    sha256: string;
  };
}
```

---

## Model Integration

### Model Registry

**Location:** `packages/ai-core/ml-service/model_registry.py`

**Models:**
- Core-01: 8.8M params, general/base
- Core-02: 20.3M params, reasoning specialist
- Core-03: 8.8M params, mathematics specialist
- Core-04: 33.4M params, knowledge specialist
- MediumTransformer: 2.5M params, legacy fallback
- Core-01-34M: 34.5M params, research candidate

### Adding a New Model

1. Create model configuration in `models/nexusai_core_0X/config/model_config.py`
2. Add entry to `model_registry.py` with:
   - Model ID
   - Checkpoint path
   - SHA-256 hash
   - Expected parameters
   - Status
3. Add routing logic in `model_router.py` if specialized
4. Run verification tests

---

## Database Integration

### Schema

**Tables:** 46 designed and migrated

**Key Tables:**
- users, conversations, messages
- memory tables (user_memory, short_term_memory, long_term_memory)
- knowledge tables (knowledge, knowledge_relations)
- agent tables (agent_registry, agent_runs, skill_registry)
- audit tables (audit_log)

### Connection

**Service:** Neon PostgreSQL  
**Client:** @nexusai/database-core  
**Schema:** nexus

### Migrations

**Location:** `database/migrations/`  
**Current:** Migration 023

---

## Testing Process

### Running Tests

```bash
# All tests
pnpm test

# Foundation tests
pnpm test:foundation

# Keyboard tests
pnpm test:keyboard

# Full validation
pnpm check
```

### Test Results

- Vitest: 203/203 passing
- Foundation: 44/44 passing
- Four Core: 13/13 passing
- Keyboard: Playwright passing
- **Total: 297/297 passing**

---

## Build Process

### Building All Packages

```bash
pnpm build
```

### Type Checking

```bash
pnpm typecheck
```

### Linting

```bash
pnpm lint
```

### Formatting

```bash
pnpm format
```

---

## Development Workflow

### Starting Development

1. Clone repository
2. Install dependencies: `pnpm install`
3. Set up environment: `cp .env.example .env`
4. Start services: `pnpm dev` (web + api + worker)
5. Start ML service: `pnpm dev:ml`

### Making Changes

1. Create feature branch
2. Make changes
3. Add tests
4. Update documentation
5. Run `pnpm check`
6. Commit changes
7. Submit pull request

---

## Security Requirements

### Secrets Management

- Never commit `.env` file
- Use `.env.example` as template
- Rotate secrets regularly
- Use environment variables in production

### Authentication

- JWT tokens expire
- HTTP-only cookies
- Secure cookie flag in production
- Password hashing with bcrypt

### Authorization

- Row-level security in database
- User isolation
- Admin role checks
- Permission boundaries

---

## Documentation Rules

### When to Document

- New features
- API changes
- Architecture changes
- Configuration changes
- Bug fixes that affect behavior

### Documentation Style

- Clear, concise language
- Code examples
- Diagrams where helpful
- Consistent formatting
- Keep up to date

---

## Release Process

### Versioning

Follow semantic versioning (MAJOR.MINOR.PATCH)

### Steps

1. Update version numbers
2. Update CHANGELOG
3. Tag release in Git
4. Create GitHub release
5. Update documentation

---

## How to Extend NexusAI

### Adding New Intelligence Modules

1. Design module interface
2. Implement in appropriate package
3. Add tests
4. Update documentation
5. Integrate with existing systems

### Adding New Models

1. Create model configuration
2. Add to model registry
3. Add routing logic
4. Train or obtain checkpoint
5. Verify SHA-256
6. Add tests

### Adding New Memory Categories

1. Design memory type
2. Implement in memory-core
3. Add database schema
4. Create migration
5. Add tests
6. Update documentation

---

## Creating Derivative Projects

### Permitted Under Apache 2.0

- Use NexusAI for personal and educational purposes
- Use NexusAI for commercial purposes
- Modify existing source code
- Improve existing functionality
- Create new features and modules
- Build new applications using NexusAI
- Create derivative projects and distributions
- Conduct research and experiments
- Share and distribute permitted modifications

### Required Attribution

- Preserve original copyright notices
- Include NOTICE file in distribution
- Acknowledge original creator
- Distinguish your modifications from original

**Suggested attribution:**
"Based on NexusAI — Original Creator: HASIBUL ONLY."

### What You Cannot Do

- Claim original authorship of NexusAI
- Remove required attribution
- Falsely claim endorsement by HASIBUL ONLY
- Remove required license and NOTICE information

---

## Preserving Original Attribution

### Required Attribution

**Original Project:** NexusAI  
**Original Creator:** HASIBUL ONLY  
**Original Repository:** https://github.com/mrhasibuldev/ai-breand

### NOTICE File

Must preserve the NOTICE file in all distributions containing NexusAI-originated material.

### Derivative Projects

Must clearly acknowledge NexusAI origin in documentation and attribution records.

---

**Original Creator:** HASIBUL ONLY  
**Project:** NexusAI - Independent Native AI Brain  
**License:** Apache License 2.0
