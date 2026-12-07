# External AI API & Hidden Dependency Audit

**Project:** NexusAI — Independent Native AI Brain  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Covers deliverable:** 4 (External AI API Dependency Audit)

**Question:** Does any external AI inference or answer-generation provider participate in NexusAI's production conversational answer path?

**Answer:** **No provider participates in the repo-evidenced answer path.** Answer generation is local PyTorch inference. This is not a claim of total independence: configuration is env-overridable and deployment state was not available (see §4).

---

## 1. Method

- Repository-wide search excluding `node_modules`, `.git`, `.next`, `__pycache__`, `dist` (spot-checked), model binaries and data corpora.
- Tokens: OpenAI, Anthropic, Claude, Gemini, Google Generative AI, HuggingFace hosted inference, Replicate, Cohere, Mistral, Groq, Together, Fireworks, DeepSeek, Ollama, LM Studio, Bedrock, Vertex, Azure OpenAI, LiteLLM, LangChain, LlamaIndex, provider env keys (`OPENAI_API_KEY`, `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, `HF_TOKEN`, `MODEL_PROVIDER`), and fallback provider logic.
- Each hit traced to imports/call sites; package presence alone was not treated as usage.

---

## 2. Findings

| # | Path / lines | Finding | Class | Operation | Answer path? |
|---|---|---|---|---|---|
| 1 | `.env.example:40-43`, `.env:13-19`, `apps/web/.env.local` | `AI_PROVIDER_ALIAS=mock`, `AI_PROVIDER_BASE_URL=`, `AI_PROVIDER_API_KEY=` | Vestigial | none | **No** — read by no source file; only docs mention them (`docs/PHASE1_AUDIT_REPORT.md:281-283`, `docs/10_DEVELOPER_SETUP.md:86-88`) |
| 2 | `packages/ai-core/ml-service/main.py:39-67, 952, 1041` | FastAPI service imports only fastapi/torch/sentencepiece/uvicorn; no HTTP client | Active | local inference | **Yes — this is the path** |
| 3 | `packages/ai-core/ml-service/model_registry.py:24-125, 194-266` | Six local `.pt` files + local SentencePiece; `torch.load` | Active | inference | **Yes** |
| 4 | `packages/ai-core/ml-service/model_router.py:150-186` | Local primary/fallback (`core-04` → `core-01`) | Active | answer generation | Yes, local only |
| 5 | `packages/ai-core/central_brain/native_model_loader.py` + `stage_c7_api.py` | Second local path via C7 (:8003) | Active | inference | Yes, local only |
| 6 | `packages/ai-core/cloud/model_loader.py:22-72`, `cloud/adapters.py:23-62` | Strict local `.pt` loads; Colab/Kaggle hardware detection | Active, non-inference | local load | No |
| 7 | `packages/ai-core/model-adapter/local-adapter.ts:89` | Only `providerAlias: 'local'`; no hosted adapter | Active | local | Indirect |
| 8 | `apps/api/src/{intelligence-engine.ts:95,118; routes/ai.ts:101,109; public-api.ts; developer.ts; ingestion.ts}` | All outbound URLs default to `127.0.0.1`/`localhost` | Active | orchestration | Routes only |
| 9 | `ml-service/acquire_datasets.py`, `data/acquire_phase9*.py`, `collect_*`, `normalize_datasets.py` | HuggingFace `datasets.load_dataset` + HF/GitHub raw URLs | Inactive offline scripts | dataset download | No; training-time only |
| 10 | `ml-service/test_native_neural_authority.py:229,287,346` | Test asserting no provider imports/refs | Test-only | policy | No |
| 11 | `packages/ai-core/data/build_unified_conv.py:80-87` | "OpenAI" only as SFT Q&A text | Historical data | none | No |
| 12 | `packages/ai-core/search/ranking/ranking.py:195-213` | `rerank_with_ai()` placeholder returns input unchanged | Inactive | no-op rerank | No |
| 13 | `apps/web/app/components/VoiceSessionManager.tsx:39-55, 206-224` | Browser `SpeechRecognition` / `speechSynthesis` | Optional client | voice I/O | Only if voice used; no key/dependency |
| 14 | `packages/ai-core/{skills,agents,tools}/**` | No HTTP/requests usage | Active | local tools | No |
| 15 | `docs/**`, `NEXUSAI_ARCHITECTURE/**`, root reports, `exports/*.zip` | Policy mentions and archival text | Docs-only | none | No |
| 16 | `.github/workflows/ci.yml:27` → `scripts/check-secrets.mjs:10` | Secret-pattern guard | CI guard | none | No |

No provider SDK appears in any `package.json`, `pnpm-lock.yaml`, or `requirements.txt` (only torch, numpy, fastapi, uvicorn, pydantic, psutil, sentencepiece, requests, bs4, lxml, nltk). Compiled `apps/api/dist`, `apps/worker/dist` and `packages/ai-core/dist` contain no provider integration.

---

## 3. Production Answer Path — Independence Result

| Path | Evidence | Result |
|---|---|---|
| Stage C7 (`:8003`) | `stage_c7_api.py` → `CentralBrain` → `native_model_loader` → local `.pt` | Local only |
| ML service (`:8000`) | `main.py` → `NexusBrain` → `model_registry` → local `.pt` | Local only |
| Public API `/chat/completions` | `public-api.ts` → IntelligenceEngine → local services | Local only |
| Search/retrieval | local ranking; `rerank_with_ai` is a no-op | Local only |
| Voice | browser Web Speech API | Third-party browser capability, not inference on NexusAI models |

**No hosted inference, embedding, reranking or answer-generation API was found in the answer path.**

---

## 4. Residual Uncertainty (explicit)

1. **Env-overridable service URLs.** `AI_SERVICE_URL` and `PYTHON_API_URL` can point at any host speaking `/orchestrate` or `/tasks`. The repo defaults are localhost; a deployment could override them. A remote host would still have to reproduce the local provenance fields, which was not verified.
2. **Actual deployment env.** `.env` is gitignored. The repository `.env`/`.env.local` contain no provider keys; the production environment file was not available.
3. **Archives and backups.** `backups/` and `archives/` matched only on corpus prose ("OpenAI" Q&A text); they were sampled, not exhaustively reviewed.
4. **Browser speech dependency.** Voice input/output uses the browser vendor's speech service; this is not model inference, but it is a third-party runtime dependency when voice is used.
5. **Training-time downloads.** HuggingFace `datasets` scripts fetch corpora offline; `datasets`/`transformers` are not in runtime requirements. No inference occurs through them.

---

## 5. Verdict

- **VERIFIED:** no external AI inference/answer provider in the repo-evidenced production answer path.
- **VERIFIED:** `AI_PROVIDER_*` variables are dead configuration.
- **VERIFIED:** both answer branches load local checkpoints only.
- **NOT VERIFIED:** the actual production environment and any remote service that could be configured through env URLs.
- **NOT CLAIMED:** full independence beyond this evidence. Independence is an architectural property to be enforced with deployment-time checks, not just a text search.

**No runtime, configuration or dependency change was made.**
