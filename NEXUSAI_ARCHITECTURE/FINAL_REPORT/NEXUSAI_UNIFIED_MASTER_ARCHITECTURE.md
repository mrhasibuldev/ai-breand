# NEXUSAI Unified Master Architecture — Reconciliation & Canonical Map

**Deliverable:** 8 (canonical)  
**Project:** NexusAI  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Status:** This file is a **reconciliation and navigation layer**, not a second master architecture.  
**Canonical master:** [`MASTER/UNIFIED_MASTER_ARCHITECTURE.md`](../MASTER/UNIFIED_MASTER_ARCHITECTURE.md)  
**Canonical visual index:** [`ARCHITECTURE_INDEX.md`](../ARCHITECTURE_INDEX.md)  
**Developer workspace:** [`WORKSPACE/index.html`](../WORKSPACE/index.html)

> Owner rule: "দ্বিতীয় Competing Master Architecture তৈরি করবে না." This document maps the 30 mandatory sections onto the existing master and diagrams; it does not restate or replace them. Where the master already documents a section, this file points to it. Where the brief asks for a section the master does not name, the mapping is stated explicitly.

---

## 1. Reconciliation Result

Two visual architectures existed before this mission:

| Architecture | Files | Decision |
|---|---|---|
| `NEXUSAI_ARCHITECTURE/` | 22–23 canonical views, workspace, master doc | **CANONICAL** — extended, not replaced |
| `NEXUSAI_VISUAL_ARCHITECTURE/` | 26 legacy assets | **RETAINED AS LEGACY** — classified in `ARCHITECTURE_INDEX.md` §3.1; nothing deleted or moved |

Duplicate concepts were merged into the canonical views (system overview, module dependencies, database ERD, execution flow — see `ARCHITECTURE_INDEX.md` §2–3). Unique legacy value is recorded, not lost:

| Legacy asset | Unique value | Where it now appears |
|---|---|---|
| Central brain diagram | Control/cognitive bands | View 05 |
| Model architecture | Layer structure | View 03 |
| Memory/knowledge diagram | Memory taxonomy | View 08 + Module 5 |
| Security / infrastructure | Deployment boundaries | Views 10, 11 |
| Agent/skill diagram | Agent types | View 09 + Module 8 |
| Multimodal architecture | Vision/audio/speech design | Module 9 (designed-only) |
| R&D / RDP | Research roadmap | Module 14 |
| `MODEL_LAB.svg` | Registry-accurate model facts | View 18 + Modules 4.8–4.9 |
| UI/UX design + 6 mockups | Design intent | Owner decision pending; retained |

**Conflict policy applied:** actual implementation is authoritative; design-only items are labelled `PLANNED` / `ARCHITECTURE_PREPARED` and are never counted as shipped capability.

---

## 2. The 30 Mandatory Sections → Canonical Location

Each row states the real state today and the future plan separately, as required.

| # | Section | Canonical documentation | Diagram | Actual state | Future plan |
|---|---|---|---|---|---|
| 1 | System Overview | Master §Executive Summary, §Architecture Layers | 01, 00 | Web → API → Central Brain / ML service path implemented; 4 local cores verified by load/gen benchmark | Scale and harden after quality gate passes |
| 2 | Application Architecture | Master Module 1–3; `apps/web`, `apps/api` | 06 | Fastify API :4000 + browser client implemented | Mobile/voice clients |
| 3 | Frontend Architecture | Master 1.1–1.4; `apps/web` | 06 | Web chat/UI implemented; not redesigned in this mission | Streaming UI, richer states |
| 4 | Backend Architecture | Master Modules 2, 3, 7; `apps/api`, `ml-service` | 04, 06 | Routes, auth, orchestration implemented; worker handlers are stubs (B13) | Implement job handlers per feature |
| 5 | API Architecture | Master 2.1, 2.4; `CONTRACTS/openapi.yaml` | 07 | `/api/v1/ai/chat`, ML `/orchestrate`, C7 chat implemented | Versioned public contract |
| 6 | Four-Core AI Architecture | Master 4.2–4.9; `FINAL_REPORT/NEXUSAI_FOUR_CORE_INTELLIGENCE_REPORT.md` | 03, 05, 18 | All four load and generate native tokens; conversation quality fails (B1) | Retrain + instruction tuning |
| 7 | Model Registry | Master 4.1, 4.8; `ml-service/model_registry.py` | 18 | SHA-256 validated registry, strict load, engine cache | Mandatory gate integration (B9) |
| 8 | Checkpoint Management | Master 4.8, 4.10; register B2/B11 | 18 | Production pointer corrected to 8.97M run3; unregistered checkpoints documented, not deleted | Register/archive each artifact |
| 9 | Tokenizer Architecture | Master 4.8; `core01/tokenizer_interface.py` | 03 | Shared BPE 8k; tokenization verified (`17`, `25` single tokens) | Unchanged (forbidden this phase) |
| 10 | Native Inference Pipeline | Master 4.9; `FINAL_REPORT/NEXUSAI_NATIVE_GENERATION_INTEGRITY.md` | 19 | Genuine autoregressive decode, no echo (B4 removed); explicit `NATIVE_GENERATION_FAILED` | KV cache + per-route caps |
| 11 | Model Routing | Master 3.4; `model_router.py` | 05, 19 | `model_id` now honoured (B3 fixed); specialist routing rejects Core-02 leak | Gate-aware routing |
| 12 | Conversational Intelligence | Master 3.1–3.3; `FINAL_REPORT/NEXUSAI_CONVERSATION_QUALITY_REPORT.md` | 05, 19 | 0/4 cores pass; 0/6 multi-turn checks | SFT on chat-formatted data |
| 13 | Context Management | Master 5.1–5.2; `central_brain` | 05, 08 | In-prompt transcript context; no persistent context engine | Real context window + summarization |
| 14 | Memory Architecture | Master Module 5 | 08 | Memory layers are architecture/partial; no verified long-term memory runtime | Implement per layer |
| 15 | Retrieval & Knowledge System | Master 5.10–5.11; register B8 | 13 | Retrieval context injected into model prompt (`_format_retrieval_context`), traced; answer authoring not proven | Indexed corpus + grounded answers |
| 16 | Language Intelligence | Master 4.2–4.5; `FINAL_REPORT/NEXUSAI_LANGUAGE_CAPABILITY_REPORT.md` | 03 | Only Core-04 writes Bengali (0.93 ratio); no core answers correctly; Banglish not demonstrated | Instruction tuning per language |
| 17 | Neural Generation | Master 4.9; views 03/19 | 03, 19 | Deterministic decode, temperature 0; repetition expected, not canned | Sampling profiles per task |
| 18 | Evaluation System | Master 11.3; `evaluation/quality_gate.py`, benchmark scripts | 22 | 6-probe gate implemented; all four cores FAIL; conversation benchmark 0/4 | Enforce gate in promotion |
| 19 | Training Lifecycle | Master 11.1–11.2; `training/` | 21 | Existing checkpoints documented; **no training performed this phase** | Run4 SFT + clean datasets |
| 20 | Model Scaling | Master Module 15; `FINAL_REPORT/NEXUSAI_MODEL_SCALING_BLUEPRINT.md` | 21 | Capacity facts corrected (20.5M / 8.97M ×3 / 2.47M); no intelligence claim from params | Parameter + data scaling plan |
| 21 | Multimodal Architecture | Master Module 9 | — | `ARCHITECTURE_PREPARED`, zero-weight manifests (B12) | Implement with trained artifacts |
| 22 | Agent Orchestration | Master Module 8; `apps/worker` | 09 | Agent/skill scaffolding; worker handlers placeholder (B13) | Implement agent runtimes |
| 23 | Security & Privacy | Master Module 10 | 10 | Auth, RLS, audit design; runtime enforcement not re-verified here | Security test pass |
| 24 | Runtime Infrastructure | Master Module 7 | 11 | Local Fastify/FastAPI processes; no deployment performed | Managed runtime |
| 25 | Monitoring & Observability | Master 7.5; trace fields in `main.py` | 11 | Request trace includes provenance, retrieval flags, prompt mode | Metrics/dashboards |
| 26 | Deployment Architecture | Master Module 7/11 | 11 | **NOT VERIFIED** — no deployment in this phase | CI + staging |
| 27 | Failure Handling | Master 4.9; views 19/22; register B4/B7 | 19, 22 | Native failure returns explicit error, no canned text; Medium can return empty (B7 open) | Remove ineligible fallbacks |
| 28 | Data Flow | Master 17 flow; view 17 | 17 | End-to-end path traced from source; live request path not exercised | Runtime trace capture |
| 29 | Developer Integration Guide | `FINAL_REPORT/NEXUSAI_DEVELOPER_ARCHITECTURE_GUIDE.md` | 14, 19 | 12-field module docs + four-core sequence diagram from source | Keep in sync per change |
| 30 | Future Expansion Architecture | Master Modules 13, 14; view 23 | 23 | Phases 2–5 designed-only | Execute after Phase 1 quality gate |

---

## 3. Visual Deliverables Map

| Required visual | Canonical file | Rendered |
|---|---|---|
| Master Mermaid source | `DIAGRAMS/MASTER/01_master_overview.mmd` | SVG + PNG ✅ |
| SVG / PNG exports | `DIAGRAMS/RENDERED/SVG/`, `DIAGRAMS/RENDERED/PNG/` | ✅ all views |
| Developer architecture workspace | `WORKSPACE/index.html` (13 sections, module navigation) | Browser-QA'd ✅ |
| Module navigation | Workspace sidebar + `ARCHITECTURE_INDEX.md` | ✅ |
| Architecture index | `ARCHITECTURE_INDEX.md` | ✅ |
| Data flow diagrams | View 13, 17 | ✅ |
| Four-core execution diagram | View 05 + 19 (sequence in developer guide) | ✅ |
| Native inference diagram | View 19 | ✅ |
| Model lifecycle diagram | View 18 + 21 | ✅ |
| Runtime dependency diagram | Views 11, 14, 20 | ✅ |

Naming convention, status color language, and module IDs are defined once in `ARCHITECTURE_INDEX.md` §4 and reused by every view.

---

## 4. Completeness and Conflict Audit

| Check | Finding |
|---|---|
| More complete architecture | `NEXUSAI_ARCHITECTURE/` — 22 rendered views, audit-accurate status, runtime evidence |
| Unique modules only in legacy | Multimodal design, R&D/RDP, UI/UX mockups (owner decision) |
| Duplicate modules | System overview ×3, module deps ×2, database ERD ×3, execution flow ×2 — consolidated |
| Old designs | Legacy exports retained and marked historical |
| New engineering updates | B2/B3/B4 fixes, B8 retrieval, B9 gate, conversation/language evidence reflected in views 18/19/22 |
| Diagram vs implementation match | Views 17/18/19/22 verified against source; views 21/23 are explicitly future |
| Developer clarity | Workspace + developer guide provide the 11 "where does it happen" questions |
| Missing dependencies | External AI provider variables are dead (B14); no external inference dependency exists |

---

## 5. Verdict

There is one master architecture. The 30 mandatory sections are each traceable to a canonical master section, a rendered view, and — where measured — a report with run artifacts. Designed-only modules are labelled as such and are not counted as implemented. No competing master, duplicate report, or deleted legacy asset was created.
