# NexusAI — Master Architecture Index

**Owner:** HASIBUL ONLY  
**Status:** Single authoritative visual architecture (supersedes all earlier diagram sets)  
**Workspace:** `WORKSPACE/index.html`  
**Render toolchain:** Mermaid 11.4.2 via `@mermaid-js/mermaid-cli`, local Chrome, config `NEXUSAI_ARCHITECTURE/.tools/mermaid-config.json` + `.tools/puppeteer-config.json`

All sources are editable `.mmd`. All 22 views have rendered SVG + PNG in `DIAGRAMS/RENDERED/` and were opened and visually inspected after rendering.

---

## 1. Required Views → Canonical Source → Render

| # | Required view | Canonical source | SVG | PNG | Class |
|---|---|---|---|---|---|
| 00 | System context (C4 L1) + external boundaries | `DIAGRAMS/MASTER/00_system_context.mmd` | `RENDERED/SVG/00_system_context.svg` | `RENDERED/PNG/00_system_context.png` | mixed |
| 01 | Overall system (7 layers) | `DIAGRAMS/MASTER/01_master_overview.mmd` | `RENDERED/SVG/01_master_overview.svg` | `RENDERED/PNG/01_master_overview.png` | mixed |
| 02 | Current vs Future status board | `DIAGRAMS/MASTER/02_current_vs_future.mmd` | `RENDERED/SVG/02_current_vs_future.svg` | `RENDERED/PNG/02_current_vs_future.png` | status |
| 03 | AI Brain core model architecture | `DIAGRAMS/AI_BRAIN/03_model_architecture.mmd` | `RENDERED/SVG/03_model_architecture.svg` | `RENDERED/PNG/03_model_architecture.png` | mixed |
| 04 | Component architecture (C4 L2 containers) | `DIAGRAMS/SYSTEM/04_component_architecture.mmd` | `RENDERED/SVG/04_component_architecture.svg` | `RENDERED/PNG/04_component_architecture.png` | mixed |
| 05 | AI Brain control + cognitive layers | `DIAGRAMS/AI_BRAIN/05_ai_brain.mmd` | `RENDERED/SVG/05_ai_brain.svg` | `RENDERED/PNG/05_ai_brain.png` | mixed |
| 06 | Application architecture (frontend/backend) | `DIAGRAMS/SYSTEM/06_application_architecture.mmd` | `RENDERED/SVG/06_application_architecture.svg` | `RENDERED/PNG/06_application_architecture.png` | mixed |
| 07 | API communication | `DIAGRAMS/SYSTEM/07_api_communication.mmd` | `RENDERED/SVG/07_api_communication.svg` | `RENDERED/PNG/07_api_communication.png` | mixed |
| 08 | Memory architecture | `DIAGRAMS/COGNITIVE/08_memory_architecture.mmd` | `RENDERED/SVG/08_memory_architecture.svg` | `RENDERED/PNG/08_memory_architecture.png` | mixed |
| 09 | Agent orchestration | `DIAGRAMS/AI_BRAIN/09_agent_orchestration.mmd` | `RENDERED/SVG/09_agent_orchestration.svg` | `RENDERED/PNG/09_agent_orchestration.png` | mixed |
| 10 | Security architecture | `DIAGRAMS/SYSTEM/10_security_architecture.mmd` | `RENDERED/SVG/10_security_architecture.svg` | `RENDERED/PNG/10_security_architecture.png` | mixed |
| 11 | Infrastructure & deployment | `DIAGRAMS/SYSTEM/11_infrastructure_deployment.mmd` | `RENDERED/SVG/11_infrastructure_deployment.svg` | `RENDERED/PNG/11_infrastructure_deployment.png` | mixed |
| 12 | Database schema map | `DIAGRAMS/DATA/12_database_erd.mmd` | `RENDERED/SVG/12_database_erd.svg` | `RENDERED/PNG/12_database_erd.png` | mixed |
| 13 | Data & knowledge pipeline | `DIAGRAMS/DATA/13_data_knowledge_architecture.mmd` | `RENDERED/SVG/13_data_knowledge_architecture.svg` | `RENDERED/PNG/13_data_knowledge_architecture.png` | mixed |
| 14 | Module / package dependencies | `DIAGRAMS/SYSTEM/14_module_dependencies.mmd` | `RENDERED/SVG/14_module_dependencies.svg` | `RENDERED/PNG/14_module_dependencies.png` | mixed |
| 17 | End-to-end data flow (live path) | `DIAGRAMS/SYSTEM/17_data_flow.mmd` | `RENDERED/SVG/17_data_flow.svg` | `RENDERED/PNG/17_data_flow.png` | current |
| 18 | Verified native model inventory | `DIAGRAMS/AI_BRAIN/18_model_inventory.mmd` | `RENDERED/SVG/18_model_inventory.svg` | `RENDERED/PNG/18_model_inventory.png` | audit |
| 19 | Native answer generation pipeline | `DIAGRAMS/AI_BRAIN/19_native_inference_path.mmd` | `RENDERED/SVG/19_native_inference_path.svg` | `RENDERED/PNG/19_native_inference_path.png` | current |
| 20 | External dependency boundary | `DIAGRAMS/SYSTEM/20_external_dependency_boundary.mmd` | `RENDERED/SVG/20_external_dependency_boundary.svg` | `RENDERED/PNG/20_external_dependency_boundary.png` | audit |
| 21 | Model scaling & evolution | `DIAGRAMS/AI_BRAIN/21_model_scaling_evolution.mmd` | `RENDERED/SVG/21_model_scaling_evolution.svg` | `RENDERED/PNG/21_model_scaling_evolution.png` | future |
| 22 | Engineering blocker map | `DIAGRAMS/AI_BRAIN/22_engineering_blockers.mmd` | `RENDERED/SVG/22_engineering_blockers.svg` | `RENDERED/PNG/22_engineering_blockers.png` | audit |
| 23 | Future development roadmap | `DIAGRAMS/MASTER/23_future_roadmap.mmd` | `RENDERED/SVG/23_future_roadmap.svg` | `RENDERED/PNG/23_future_roadmap.png` | future |

Contracts: `CONTRACTS/openapi.yaml` (kept as the existing API contract reference; no regeneration performed).

---

## 2. Phase A Reconciliation Matrix

| Architecture view | Existing source(s) found | Quality before | Duplicate? | Decision | Verified render |
|---|---|---|---|---|---|
| System context / boundaries | none | — | no | Created (C4 L1) | 00 ✅ |
| Overall 7-layer system | `UNIFIED_MASTER_ARCHITECTURE.md` §7 inline mermaid; `DIAGRAMS/system_overview.mmd`; `docs/architecture/master/diagrams/source/01_system_overview.mmd` | low (sprawl, per-node inline styles, unreadable) | ×3 | Rewritten once as 01; legacy copies marked historical | 01 ✅ |
| Core model | prose only (no diagram) | — | no | Created | 03 ✅ |
| Component / container | `docs/architecture/master/diagrams/source/04_component_architecture.mmd` | medium (synthetic SQL node, sprawl) | ×1 | Rewritten as C4 L2 | 04 ✅ |
| AI Brain | `docs/architecture/master/diagrams/source/05_ai_brain.mmd` | low-medium | ×1 | Rewritten (A/B/skill/resource bands) | 05 ✅ |
| Application | none | — | no | Created | 06 ✅ |
| API communication | none | — | no | Created | 07 ✅ |
| Memory | none | — | no | Created | 08 ✅ |
| Agent orchestration | none | — | no | Created | 09 ✅ |
| Security | none | — | no | Created | 10 ✅ |
| Infrastructure / deployment | none (prose only) | — | no | Created | 11 ✅ |
| Database | `DIAGRAMS/database_erd.mmd`; `docs/architecture/master/diagrams/source/12_database_erd.mmd`; `NEXUSAI_VISUAL_ARCHITECTURE/EXPORTS/DATABASE_ERD.svg` | unreadable (single-row erDiagram at ~45 tables) | ×3 | Replaced by grouped schema map (erDiagram limitation documented in source header) | 12 ✅ |
| Data & knowledge | none | — | no | Created | 13 ✅ |
| Module dependencies | `DIAGRAMS/module_dependencies.mmd` | low (sprawl) | ×1 | Rewritten as package-level graph | 14 ✅ |
| Current vs future | none | — | no | Created | 02 ✅ |
| End-to-end flow | `DIAGRAMS/ai_execution_flow.mmd`; `docs/architecture/master/diagrams/source/17_data_flow.mmd` | medium | ×2 | Rewritten as numbered sequence view | 17 ✅ |

---

## 3. Historical / Superseded Sources (retained, not deleted or moved)

| Path | Reason | Superseded by |
|---|---|---|
| `DIAGRAMS/system_overview.mmd` | duplicate, low readability | `MASTER/01_master_overview.mmd` |
| `DIAGRAMS/module_dependencies.mmd` | duplicate, sprawl | `SYSTEM/14_module_dependencies.mmd` |
| `DIAGRAMS/database_erd.mmd` | duplicate, erDiagram unreadable at scale | `DATA/12_database_erd.mmd` |
| `DIAGRAMS/ai_execution_flow.mmd` | duplicate | `SYSTEM/17_data_flow.mmd` |
| `docs/architecture/master/diagrams/source/*.mmd` (6 files) | earlier source set | canonical files above |
| `NEXUSAI_VISUAL_ARCHITECTURE/EXPORTS/NEXUSAI_COMPLETE_MASTER_ARCHITECTURE.svg` | hand-written, pre-audit, not status-accurate | view 01 + workspace |
| `NEXUSAI_VISUAL_ARCHITECTURE/EXPORTS/DATABASE_ERD.svg` | hand-written, pre-audit | view 12 |
| `docs/architecture/master/diagrams/*.mmd` rendered copies (if present) | earlier render set | `DIAGRAMS/RENDERED/` |

Per owner constraint: no legacy asset was deleted, moved, or overwritten; they are marked historical here only.

### 3.1 Legacy `NEXUSAI_VISUAL_ARCHITECTURE/` reconciliation (2026-12-07)

26 files audited. Full per-file matrix with unique content and value: `FINAL_REPORT/LEGACY_ARCHITECTURE_RECONCILIATION.md`.

| Class | Count | Assets |
|---|---|---|
| A Fully integrated | 0 | — |
| B Partially integrated | 8 | central brain, model architecture, memory/knowledge, database/API/dataflow, security, infrastructure, agent/skill, roadmap |
| C Not integrated · future value | 2 | multimodal architecture, R&D/RDP |
| D Duplicate | 6 | master overview doc, master SVG, database ERD SVG, 3 Bangla report copies |
| E Obsolete | 3 | deliverable inventory, audit summary, final completion snapshot |
| F Owner decision | 7 | UI/UX design doc + 6 mockup SVGs (incl. MODEL_LAB and intelligence dashboard) |

**Removal decision: RETAIN.** Conditions 1–4 of the removal rule are not all satisfied: UI/UX and multimodal designs exist only in the legacy directory, and `MODEL_LAB.svg` held registry-accurate model facts. No file was deleted or moved; owner approval is required before any removal.

---

## 4. Status Color Language (all views)

| Meaning | Fill / stroke | Line |
|---|---|---|
| Implemented & runtime-verified | `#D1FAE5` / `#059669` | solid |
| Partially implemented | `#FEF3C7` / `#D97706` | solid |
| Architecturally prepared | `#DBEAFE` / `#2563EB` | dashed 6 4 |
| Planned / future | `#EDE9FE` / `#7C3AED` | dashed 2 4 |
| Datastore | `#E0F2FE` / `#0284C7` | solid |
| Actor / client | `#FFFFFF` / `#334155` | solid |
| External service | `#F1F5F9` / `#64748B` | dashed |
| Prohibited (ADR-002 external AI) | `#FEE2E2` / `#DC2626` | solid red |

---

## 5. Render Verification Log

All 22 views rendered at 1500–1600 px width. Views 02, 04, 05, 06, 09, 10, 11, 12, 14 were redesigned after first-pass inspection (sprawl, staircase, unreadable ERD, synthetic nodes, overflowing labels), re-rendered, and re-inspected. No parse errors, no broken edges, no overlapping nodes remain. Residual note: 05 and 09 are tall (layered lists); 14 is a dependency graph with expected edge crossings. All labels are readable at native SVG size.

**QA pass (2026-12-07):** independent re-validation against the repository corrected six views and re-rendered them: 14 now uses only real `package.json` edges (removed invented web→contracts, auth→domain, memory→repos, config back-edge, etc.); 09 removed the duplicate `agent_registry` store node, states 25 registered skills, and was re-laid out in bands; 12 relationship directions/labels now match migration DDL (agent_executions → agent_tasks, logical agent_id links dotted); 05/03 corrected skill and checkpoint counts; 06 corrected the worker claim. Details: `FINAL_REPORT/VISUAL_MASTER_ARCHITECTURE_QA_VALIDATION_REPORT.md`.

**Native AI audit & future views (2026-12-07):** six new views added (18–23) and four existing views corrected: 03 now states measured parameters (Core-04 33.68M primary, Core-01 8.97M, Core-02 20.54M, Core-03 8.97M, 34M candidate, Medium 2.47M); 02 moves Core-02/03/04 to current-partial; 17 traces Stage C7 (:8003) first with ML (:8000) fallback; 07 adds the C7 internal service. Blocker map (22) and scaling view (21) were re-laid out after inspection to remove cluster overlap and edge spaghetti. Details: `FINAL_REPORT/NATIVE_AI_AUDIT_REPORT.md`, `FINAL_REPORT/LEGACY_ARCHITECTURE_RECONCILIATION.md`.

**Post-fix re-render (2026-12-07, four-core mission):** view 19 removes the canned `Received:` fallback and shows explicit `NATIVE_GENERATION_FAILED` → ML fallback; view 22 moves B2/B3/B4 from P0 to a RESOLVED cluster and marks B5 mitigated. Both re-rendered to SVG+PNG and inspected. The 12 canonical mission reports, benchmark and gate artifacts are listed in `FINAL_REPORT/NEXUSAI_MASTER_PROGRESS_TRACKER.md` and linked from workspace section 13.

**Expanded-evidence re-render (2026-12-08):** view 17 now shows local search → `_format_retrieval_context` → `NexusBrain` and removes the stale "canned Received echo" note; view 22 marks B8 retrieval and B9 gate as implemented (◐), states conversation 0/4 and multi-turn 0/6 for B1. Both re-rendered to SVG+PNG and inspected.

Reproduce a render:

```bash
# run from NEXUSAI_ARCHITECTURE/
PUPPETEER_SKIP_DOWNLOAD=1 npx -y @mermaid-js/mermaid-cli@11.4.2 \
  -i DIAGRAMS/<dir>/<view>.mmd \
  -o DIAGRAMS/RENDERED/SVG/<view>.svg \
  -c .tools/mermaid-config.json \
  -p .tools/puppeteer-config.json
```

---

## 6. Supporting Folders

- `MASTER/` — authoritative `UNIFIED_MASTER_ARCHITECTURE.md` (architecture truth), governance, principles, phase records
- `DIAGRAMS/` — editable sources (`MASTER/ SYSTEM/ AI_BRAIN/ COGNITIVE/ DATA/`) and rendered visuals
- `CONTRACTS/` — `openapi.yaml`
- `WORKSPACE/` — navigable HTML workspace (this index's entry point)
- `DISCOVERY/`, `FINAL_REPORT/` — audit trail and reports
- Domain folders `SYSTEM/ AI_BRAIN/ AGENT_SYSTEM/ COGNITIVE/ DATA/ MULTIMODAL/ GOVERNANCE/` — architecture prose per domain (pre-existing)
