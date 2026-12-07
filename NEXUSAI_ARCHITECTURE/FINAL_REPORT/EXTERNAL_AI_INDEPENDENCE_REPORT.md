# External AI Independence Report

**Project:** NexusAI — Four-Core Native Intelligence  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Deliverable:** H  
**Rule:** repository evidence and runtime evidence are reported separately. No provider name is assumed absent because a search missed it.

---

## 1. Repository Evidence (re-verified 2026-12-07)

| Check | Result |
|---|---|
| Provider SDKs in runtime deps | None. No `openai`, `@anthropic-ai`, `@google/generative-ai`, `cohere`, `groq` in `package.json`/lockfile/requirements |
| Outbound AI endpoints in answer path | None. All defaults are `127.0.0.1` / `localhost` |
| `AI_PROVIDER_*` variables | Present in env/docs but **read by no source file** (dead config) |
| Provider-name hits in source | Dataset URLs (`openai/gsm8k`, grade-school-math), corpus prose, and the word “coherence” — not inference |
| Stage C7 | `stage_c7_api.py` → `CentralBrain` → local `.pt` only |
| ML service | `main.py` → `NexusBrain` → `model_registry` → local `.pt` only |
| TypeScript adapter | `local-adapter.ts` only `providerAlias: 'local'`; no hosted adapter |
| Search/rerank | local ranking; `rerank_with_ai` is a placeholder no-op |
| Voice | browser Web Speech API (vendor speech, not model inference; only when voice is used) |
| CI guard | `scripts/check-secrets.mjs` blocks provider key patterns |

## 2. Runtime Evidence (2026-12-07)

| Test | Result |
|---|---|
| In-process manual generation, 4 cores | local `torch.load` + `model.generate`; provenance SHA per core |
| `/orchestrate` via FastAPI TestClient | response_source `NEURAL_MODEL`; `model_used` equals requested core |
| Auto/collaborative mode | four local models attempted sequentially; Core-04 selected |
| Outbound network during generation | none observed; no HTTP client imported in the inference path |

**Caveat:** the live `:8003` / `:8000` services were not running during this audit, so the C7 service was verified by source and unit behaviour, not a live deployment call.

## 3. Deployment Uncertainty (explicit)

1. **Env-overridable URLs.** `PYTHON_API_URL`, `AI_SERVICE_URL` can point at any host. Repo defaults are localhost; a deployment could override them.
2. **Production `.env`.** Gitignored and unavailable. The repo `.env`/`.env.local` contain no provider keys.
3. **Remote service identity.** If an operator pointed `AI_SERVICE_URL` at a remote service speaking `/orchestrate`, this audit would not detect it from the repository.
4. **Archives/backups.** Sampled, not exhaustively reviewed; matches were corpus prose.

## 4. Verdict

- **VERIFIED (repo + local runtime):** no external AI inference or answer-generation provider participates in the audited path.
- **VERIFIED:** both branches load NexusAI checkpoints only; canned echo removed.
- **NOT VERIFIED:** production environment and any env-configured remote service.
- **NOT CLAIMED:** total independence. Independence is a deployment property that must be enforced with startup provenance checks, not only a text search.
