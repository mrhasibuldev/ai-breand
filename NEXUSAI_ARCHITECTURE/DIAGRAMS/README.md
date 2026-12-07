# NexusAI Architecture Diagrams

**Project:** NexusAI
**Creator:** HASIBUL ONLY
**Toolchain:** Mermaid 11.4.2 (`@mermaid-js/mermaid-cli`) · local Chrome · shared config in `../.tools/`

This folder holds the **canonical editable sources** and the **verified rendered outputs** for the single authoritative NexusAI visual architecture. Full view-to-source mapping, reconciliation matrix and supersession register: [`../ARCHITECTURE_INDEX.md`](../ARCHITECTURE_INDEX.md). Navigable presentation: [`../WORKSPACE/index.html`](../WORKSPACE/index.html).

---

## Canonical Sources

| Folder | Views |
|---|---|
| `MASTER/` | `00_system_context` (C4 L1), `01_master_overview` (7 layers), `02_current_vs_future`, `23_future_roadmap` |
| `AI_BRAIN/` | `03_model_architecture`, `05_ai_brain`, `09_agent_orchestration`, `18_model_inventory`, `19_native_inference_path`, `21_model_scaling_evolution`, `22_engineering_blockers` |
| `SYSTEM/` | `04_component_architecture` (C4 L2), `06_application_architecture`, `07_api_communication`, `10_security_architecture`, `11_infrastructure_deployment`, `14_module_dependencies`, `17_data_flow`, `20_external_dependency_boundary` |
| `COGNITIVE/` | `08_memory_architecture` |
| `DATA/` | `12_database_erd` (grouped schema map), `13_data_knowledge_architecture` |

All 22 views are rendered to `RENDERED/SVG/` and `RENDERED/PNG/` and were opened and inspected after rendering.

## Rendering

```bash
# run from NEXUSAI_ARCHITECTURE/
PUPPETEER_SKIP_DOWNLOAD=1 npx -y @mermaid-js/mermaid-cli@11.4.2 \
  -i DIAGRAMS/<folder>/<view>.mmd \
  -o DIAGRAMS/RENDERED/SVG/<view>.svg \
  -c .tools/mermaid-config.json \
  -p .tools/puppeteer-config.json
```

PNG: same command with `-o .../PNG/<view>.png -w 1500` (add `-H` height or let it auto-size).

## Legacy Files in This Folder (historical — not deleted)

`system_overview.mmd`, `module_dependencies.mmd`, `database_erd.mmd`, `ai_execution_flow.mmd` are duplicates of earlier work, retained for traceability and marked superseded in the Architecture Index.

---

## Status Legend

| Swatch | Meaning |
|---|---|
| 🟢 green solid | Implemented and runtime-verified |
| 🟡 amber solid | Partially implemented |
| 🔵 blue dashed (6 4) | Architecturally prepared |
| 🟣 purple dashed (2 4) | Planned / future |
| 🔷 light blue cylinder | Datastore |
| ⬜ white box | Actor / client |
| ⬛ gray dashed | External service |
| 🔴 red | Prohibited (external AI inference, ADR-002) |

**Original Creator:** HASIBUL ONLY
