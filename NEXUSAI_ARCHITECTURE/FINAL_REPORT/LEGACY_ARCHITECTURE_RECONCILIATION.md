# Legacy Architecture Reconciliation Report

**Project:** NexusAI — Independent Native AI Brain  
**Owner:** HASIBUL ONLY  
**Date:** 2026-12-07  
**Covers deliverables:** 1 (Legacy Reconciliation), 2 (Integrated Future Architecture Inventory), 11 (Legacy Directory Removal Assessment)

**Scope:** Read-only audit of `NEXUSAI_VISUAL_ARCHITECTURE/` (26 files) against the authoritative `NEXUSAI_ARCHITECTURE/`. No file in the legacy directory was deleted, moved or modified.

**Classifications:** A Fully Integrated · B Partially Integrated · C Not Integrated — Future Value · D Duplicate · E Obsolete · F Requires Owner Decision

---

## 1. Per-File Reconciliation

| # | Legacy path | Purpose | Unique information | Value | Class | Disposition |
|---|---|---|---|---|---|---|
| 1 | `MASTER_OVERVIEW/01_MASTER_ARCHITECTURE.md` | Single all-layer Mermaid view with per-node status | Combines multimodal + agent/skill layers in one view; no unique architecture | Low | D | Superseded by views 01/05/09/10 |
| 2 | `CENTRAL_BRAIN/02_CENTRAL_BRAIN_ARCHITECTURE.md` | A/B module map, interaction, dependency, task state machine | Per-module duties, simple-vs-complex routing state machine, B-12 dependency graph | Med | B | Module duties/state machines folded into AI Brain sections; unique flow detail remains historical |
| 3 | `MODEL_ARCHITECTURE/03_MODEL_ARCHITECTURE.md` | Model ecosystem, routing, collaboration, matrix, lifecycle | Routing decision tree with quality-fail fallback, parallel collaboration sequence, responsibility matrix, specialised model concepts | High | B | Routing/collaboration now in views 03/18/19/21; matrix not recreated |
| 4 | `MEMORY_KNOWLEDGE/04_MEMORY_KNOWLEDGE_ARCHITECTURE.md` | 10 memory types, storage, retrieval, lifecycle, learning loop | Retention state machine (privacy → active → archive/purge), retrieval filter/rank flow, learning loop with approval gate | High | B | Lifecycle/retention/learning loop adopted in Master §14.3; current views 08/13 remain |
| 5 | `DATABASE_API_DATAFLOW/05_DATABASE_API_ARCHITECTURE.md` | ERD, dataflow, API layers, auth, file flow, domain mindmap | DB domain mindmap, multimodal upload flow, service port map incl. Stage C7 :8003 | Med | B | ERD/API superseded by verified 12/07; port map confirmed by audit; mindmap not recreated |
| 6 | `SECURITY_GOVERNANCE/06_SECURITY_ARCHITECTURE.md` | Security layers, authz, agent permissions, memory ACL | Tool-risk escalation flow, human-approval sequence, memory owner/consent ACL flow | Med | B | Concepts in view 10 + Master; detailed sequences historical |
| 7 | `INFRASTRUCTURE/07_INFRASTRUCTURE_ARCHITECTURE.md` | Infra, deployment, monitoring, scalability | CDN/LB/read-replica topology, promotion path, scalability ladder incl. sharding/distributed inference | Low–Med | B | Current infra in view 11; future scaling ladder folded into view 21 |
| 8 | `UI_UX_DESIGN/08_UI_UX_DESIGN.md` | Navigation, screens, journey, design system | Five-screen IA, design tokens, 3 breakpoints, component map | High | F | No UI/UX domain exists in authoritative set; owner decision required |
| 9 | `AGENT_SKILL_SYSTEM/09_AGENT_SKILL_ARCHITECTURE.md` | Agent/skill system, comms, dependencies, execution, approval | Agent-to-agent graph, skill dependency map, HITL execution sequence, autonomous task state machine | Med | B | Current registries in view 09; comms/dependency/HITL adopted in Master §14.3 |
| 10 | `MULTIMODAL/10_MULTIMODAL_ARCHITECTURE.md` | 8 multimodal subsystems, processing, cross-modal reasoning | Image/audio/video/spatial pipelines, detection capabilities, cross-modal memory tagging | High | C | Design-only; referenced in Master §14.3 and roadmap view 23 |
| 11 | `RND_RDP/11_RND_RDP_ARCHITECTURE.md` | R&D mindmap, research loop, experiment lifecycle | 10 research branches: bn/banglish modelling, cross-lingual transfer, quantization/pruning/distillation, hardware optimisation | High | C | Design-only; referenced in Master §14.1 and view 21 |
| 12 | `ROADMAP/12_IMPLEMENTATION_ROADMAP.md` | Gantt + dependency graph | 12 phases with durations/ordering, layered dependency graph | High | B | Ordering folded into gate-based view 23; legacy durations not asserted |
| 13 | `DELIVERABLE_INVENTORY.md` | Inventory | None — stale (claims empty exports, 57 diagrams) | None | E | Superseded by `ARCHITECTURE_INDEX.md` |
| 14 | `AUDIT_SUMMARY_ENGLISH.md` | Quality audit | 7 findings / 3 corrections | Low | E | Superseded by QA validation report |
| 15 | `FINAL_COMPLETION_REPORT_ENGLISH.md` | Completion snapshot | Asset list, no-code-change confirmation | Low | E | Superseded by tracker phases A–J |
| 16 | `CHUDONG_REPORT_BANGLA.md` | Bangla walkthrough | Translation/expansion of the 12 domain docs | Low | D | Duplicate |
| 17 | `FINAL_COMPLETION_REPORT_BANGLA.md` | Bangla completion report | Mockup descriptions | Low | D | Duplicate; internally inconsistent counts |
| 18 | `TECHNICAL_QUALITY_AUDIT_REPORT_BANGLA.md` | Bangla audit | Translation of the English audit | Low | D | Duplicate |
| 19 | `EXPORTS/NEXUSAI_COMPLETE_MASTER_ARCHITECTURE.svg` | Hand-written master | None; pre-audit status colours | None | D | Superseded by views 01 + workspace |
| 20 | `EXPORTS/DATABASE_ERD.svg` | Hand-written ERD, 13 entities | Logical entity model with FK notes | Low | D | Superseded by verified 46-table view 12 |
| 21 | `EXPORTS/UI_MOCKUPS/DESKTOP_CHAT.svg` | Chat mockup | Sidebar history, model/language selectors, confidence badges, BN/Banglish transcript | High | F | Owner decision; mockup set not integrated |
| 22 | `EXPORTS/UI_MOCKUPS/MOBILE_CHAT.svg` | Mobile mockup | Bottom nav (Chat/Orbit/Settings), model+language badges, confidence chips | High | F | Owner decision |
| 23 | `EXPORTS/UI_MOCKUPS/DESKTOP_SETTINGS.svg` | Settings mockup | 7-section IA, memory duration presets, quota meter, E2E-encryption toggle (unverified) | Med | F | Owner decision |
| 24 | `EXPORTS/UI_MOCKUPS/ORBIT_VOICE.svg` | Voice mockup | Listening/pause states, visualiser, active-model/context panel | Med | F | Owner decision; Orbit remains partial |
| 25 | `EXPORTS/UI_MOCKUPS/MODEL_LAB.svg` | Model Lab mockup | Registry-accurate facts (34.5M/20.3M/8.8M/33.4M/2.5M, d_model 384/16 layers/vocab 8000, "requires SFT") | High | F | Owner decision; facts used to validate this audit |
| 26 | `EXPORTS/UI_MOCKUPS/INTELLIGENCE_DASHBOARD.svg` | Ops dashboard mockup | Brain gauges, collaboration trace, memory metrics, approval queue | High | F | Owner decision; no dashboard view exists |

**Counts:** A 0 · B 8 · C 2 · D 6 · E 3 · F 7 = 26.

---

## 2. Unique Diagram Sources Only in Legacy

These have no editable `.mmd` equivalent in the authoritative set and are the main reason removal is blocked:

- Multimodal processing/architecture diagrams (`MULTIMODAL/10…`).
- R&D mindmap, research loop and experiment lifecycle (`RND_RDP/11…`).
- Roadmap Gantt and dependency graph (`ROADMAP/12…`) — superseded conceptually by view 23 but not a source copy.
- State machines: Central Brain task lifecycle, memory lifecycle, autonomous task lifecycle.
- Agent-to-agent communication graph, skill dependency map, permission escalation sequence.
- Auth/authz/human-approval sequences, DB domain mindmap, multimodal file flow, routing matrix, scalability ladder.
- UI/UX navigation, journey, breakpoint and component diagrams; six mockup SVGs.
- Both hand-written master SVGs (already superseded, no source).

---

## 3. Integrated Future Architecture Inventory

Future designs adopted into the authoritative architecture as **designed-only**:

| Future capability | Source | Integrated where | Status |
|---|---|---|---|
| Model scaling stages and enablers | legacy 03 + new audit | View 21, Master Module 15 | Planned (planning envelope) |
| Gate-based roadmap | legacy 12 | View 23 | Planned |
| Memory retention lifecycle + learning loop | legacy 04 | Master §14.3 | Designed |
| Agent comms, skill dependencies, HITL approval | legacy 09 | Master §14.3 | Designed |
| Multimodal pipelines + cross-modal memory | legacy 10 | Master §14.3 | Designed |
| R&D branches (bn modelling, compression, hardware) | legacy 11 | Master §14.1, view 21 | Designed |
| Orbit voice session | legacy mockup + current code | Master (partial), workspace note | Partial |
| UI/UX five-screen IA, tokens, mockups | legacy 08 + SVGs | Not integrated | Owner decision |
| Intelligence operations dashboard | legacy mockup | Not integrated | Owner decision |

---

## 4. Legacy Directory Removal Assessment (Deliverable 11)

The removal rule required all six conditions. Result:

| Condition | Status | Evidence |
|---|---|---|
| 1. All unique information integrated | **NOT SATISFIED** | Multimodal, R&D, UI/UX and state-machine designs remain legacy-only |
| 2. All valuable future designs preserved | **PARTIAL** | Scaling/roadmap/memory/agent designs preserved; UI/UX mockups not |
| 3. No required diagram source exists only in legacy | **NOT SATISFIED** | No `.mmd` equivalents for multimodal, R&D, roadmap Gantt, UI/UX, mockups |
| 4. No active doc/script/workspace depends on it | **SATISFIED** | No runtime or build dependency found; legacy paths only referenced as historical sources in Master/Index |
| 5. Current architecture has all navigation/references | **SATISFIED** | Workspace + index cover the authoritative 22 views |
| 6. Owner will not lose necessary information | **NOT SATISFIED (no approval)** | No explicit owner approval to delete; MODEL_LAB facts and UI/UX material are unique |

**Decision: RETAIN `NEXUSAI_VISUAL_ARCHITECTURE/`.** No deletion, move or backup copy was performed. If the owner later approves, the safe-removal set is: 3 Bangla report copies, the two hand-written SVGs, and the 3 obsolete audit/inventory snapshots — **after** UI/UX and multimodal decisions are recorded.

---

## 5. Evidence Status

- **VERIFIED:** 26 files inventoried and read; current architecture cross-checked.
- **VERIFIED:** No legacy file was modified, deleted or moved.
- **NOT VERIFIED:** Actual use of legacy mockups in any deployed UI.
- **BLOCKED:** Legacy removal (owner approval required).
