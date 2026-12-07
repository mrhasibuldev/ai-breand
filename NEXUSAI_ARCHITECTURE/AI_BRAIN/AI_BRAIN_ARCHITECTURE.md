# NexusAI — AI Brain Architecture

**Project:** NexusAI  
**Creator:** HASIBUL ONLY  
**Layer:** Layer 3 (Orchestration) + Layer 4 (Intelligence)

---

## Central Brain

**Status:** PARTIALLY_IMPLEMENTED ⚠️  
**Modules:** 17 total (5 Layer A + 12 Layer B)  
**Implementation:** 1/17 (5.9%)

**Layer A (Control):**
- A-01 Task Understanding - 🔴 PLANNED
- A-02 Capability Selection - 🔴 PLANNED
- A-03 Model Routing - 🟡 PARTIALLY_IMPLEMENTED
- A-04 Coordination - 🔴 PLANNED
- A-05 Aggregation - 🔴 PLANNED

**Layer B (Cognitive):**
- B-01 Perception - 🔴 PLANNED
- B-02 Conversational - 🔴 PLANNED
- B-03 Language - 🔴 PLANNED
- B-04 Reasoning - 🔴 PLANNED
- B-05 Decision - 🔴 PLANNED
- B-06 Planning - 🔴 PLANNED
- B-07 Memory - 🔴 PLANNED
- B-08 Knowledge - 🔴 PLANNED
- B-09 Learning - 🔴 PLANNED
- B-10 Creative - 🔴 PLANNED
- B-11 Social & Contextual - 🔴 PLANNED
- B-12 Self-Evaluation - 🔴 PLANNED

**Location:** `packages/ai-core/central_brain/central_brain.py`

---

## Model Registry

**Status:** PARTIALLY_IMPLEMENTED ⚠️  
**Models:** 6 total

**Models:**
- Core-01: General Intelligence - 🟡 PARTIALLY_IMPLEMENTED (checkpoints exist)
- Core-02: Language & Conversational - 🟠 ARCHITECTURALLY_PREPARED
- Core-03: Reasoning & Math - 🟠 ARCHITECTURALLY_PREPARED
- Core-04: Knowledge - 🟠 ARCHITECTURALLY_PREPARED
- MediumTransformer: Lightweight - 🟡 PARTIALLY_IMPLEMENTED
- Core-01-34M: Research - 🟠 ARCHITECTURALLY_PREPARED

**Location:** `packages/ai-core/models/`

---

## Model Router

**Status:** PARTIALLY_IMPLEMENTED ⚠️  
**Capability:** Auto mode, explicit selection, task-based routing (partial)

**Location:** `packages/ai-core/central_brain/`

---

## AI Execution Flow

**Current Path:**
User Input → Web UI → API → External ML Service Proxy → Model Checkpoint → Response

**Target Path:**
User Input → Web UI → API → Central Brain → Model Router → Internal Model → Response

**Status:** CURRENT IMPLEMENTATION EXTERNAL, TARGET NATIVE

---

**Original Creator:** HASIBUL ONLY
