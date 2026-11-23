# NexusAI Future-Ready Multi-Model Conversation, Live Voice & Adaptive AI Architecture

# Master Engineering Audit and Implementation Blueprint

**Date:** 2026-11-20
**Audit Type:** READ-ONLY Forensic Investigation
**Status:** COMPLETE
**Prepared By:** Devin (AI Coding Agent)

---

## Executive Summary

This report provides a comprehensive forensic audit of NexusAI's current architecture and proposes a future-ready implementation blueprint for multi-model conversation, live voice, multiple voice profiles, and 2050-style UI.

**Current State:**

- Functional text-based AI with 5 registered models (Core-01 through Core-04, plus Medium fallback)
- All Cores share the same Transformer implementation but have independent weights
- Model registry with SHA-256 validation exists
- Language detection and intent routing implemented
- No ASR, TTS, or voice components exist
- No 2050 Universe visual components exist
- Hardware limitations: 8GB RAM, no CUDA GPU, 1.6GB free storage

**Key Finding:** The architecture is well-structured for model registry and routing, but requires significant new development for voice, multi-model expansion, and futuristic UI.

**Recommendation:** Implement multi-model architecture foundation first, then add voice capabilities and 2050 UI in phases as hardware permits.

---

## 1. Current NexusAI Model Status

### Model Inventory (VERIFIED)

| Model             | Params | Architecture              | Checkpoint                                      | Status               | Specialization         |
| ----------------- | ------ | ------------------------- | ----------------------------------------------- | -------------------- | ---------------------- |
| **nexus-core-01** | 8.8M   | d256·L6·H8·ff1024·len512  | `checkpoints_core01_run3/checkpoint_final.pt`   | candidate_primary    | general/base LM        |
| **nexus-core-02** | 20.3M  | d384·L8·H12·ff1536·len512 | `checkpoints_core02_sft_v2/checkpoint_final.pt` | specialist_reasoning | reasoning specialist   |
| **nexus-core-03** | 8.8M   | d256·L6·H8·ff1024·len512  | `checkpoints_core03_sft_v2/checkpoint_final.pt` | specialist_math      | mathematics specialist |
| **nexus-core-04** | 33.4M  | d512·L8·H8·ff2048·len512  | `checkpoints_core04_sft_v3/checkpoint_final.pt` | specialist_knowledge | knowledge/memorization |
| **nexus-medium**  | 2.5M   | d128·L2·H2·ff512·len128   | `checkpoints_medium/final_model.pt`             | fallback             | legacy fallback only   |

**Classification:** VERIFIED - All 5 models registered and loadable

### Architecture Reality (VERIFIED)

**Finding:** All four Cores (Core-01 through Core-04) share the SAME Transformer implementation from `packages/ai-core/core01/transformer.py` but have INDEPENDENT configurations, weights, datasets, and training runs.

**Evidence:** `packages/ai-core/nexus_core.py` lines 4-8 and 58, `model_registry.py` MODEL_DEFS

**Classification:** VERIFIED - Same architecture family, independent models

### Model Capabilities (VERIFIED)

**Core-01:**

- Undertrained, English-biased
- 38/56 non-empty responses in test suite
- Immediate EOS on many chat prompts
- Not a working conversational model

**Core-02:**

- Template collapse (~5 memorized responses)
- 60% train-set duplication
- Limited generalization beyond templates

**Core-03:**

- Poor math performance (9.2% held-out numeric accuracy)
- Emits bare numbers
- Unreliable for mathematical tasks

**Core-04:**

- Best among cores (90% exact match on English QA)
- Prompt-insensitive recall over 318-record KB
- Narrow memorization, not general knowledge

**Classification:** VERIFIED - No core is a working conversational model

### Tokenizer (VERIFIED)

**Type:** SentencePiece BPE
**Vocabulary:** 8,000 tokens
**Location:** `data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model`
**Known Limits:** Banglish fragmentation, UNK on unseen foreign scripts

**Classification:** VERIFIED

---

## 2. Existing Chat and Voice Capability Status

### Chat Message Flow (VERIFIED)

**Complete Execution Map:**

```
User Input (Web UI)
    ↓
apps/web/lib/backend-conversation.ts
    ↓
POST /api/v1/ai/chat
    ↓
apps/api/src/routes/ai.ts
    ↓
fetch http://127.0.0.1:8000/orchestrate
    ↓
packages/ai-core/ml-service/main.py (FastAPI)
    ↓
detect_language_v2() → Language Detection
    ↓
classify_intent_v2() → Intent Classification
    ↓
Routing Decision:
  - MATH intent → try_math_tool() → Deterministic
  - GREETING/FAREWELL/IDENTITY/CAPABILITY → Deterministic
  - KNOWLEDGE intent → Simple retrieval → Neural fallback
  - REASONING intent → Core 2 → Neural fallback
  - Otherwise → NexusBrain.generate() → Neural
    ↓
TextGenerator.generate() or registry.generate()
    ↓
Quality Filter
    ↓
Fallback (if rejected)
    ↓
Response with diagnostics
    ↓
JSON response to apps/api
    ↓
JSON response to apps/web
```

**Classification:** VERIFIED

### Existing Inference Interfaces (VERIFIED)

**Model Registry:** `packages/ai-core/ml-service/model_registry.py`

- Central registry of all models
- SHA-256 validation
- Strict state-dict loading
- Model metadata (params, config, languages, RAM estimate)

**Model Router:** `packages/ai-core/ml-service/model_router.py`

- Language detection (Bengali/English/Banglish/Mixed)
- Intent classification (MATH, GREETING, KNOWLEDGE, REASONING, etc.)
- Model routing to specialists
- Deterministic handler routing

**Classification:** VERIFIED

### Existing API and ML Service Communication (VERIFIED)

**Web → API:** HTTP POST to `http://127.0.0.1:4000/api/v1/ai/chat`
**API → ML:** HTTP POST to `http://127.0.0.1:8000/orchestrate`
**ML Service:** FastAPI on port 8000
**Response Format:** JSON with model provenance

**Classification:** VERIFIED

### Existing Conversation and Context Handling (PARTIALLY VERIFIED)

**Current Implementation:**

- In-memory dictionary for conversation context
- Session-only (not persistent)
- Last 10 messages per conversation
- Database-based conversation storage (Neon PostgreSQL)

**Limitations:**

- Context not persistent across sessions
- No long-term memory
- Cloud database (not fully local-first)

**Classification:** PARTIALLY VERIFIED

### Existing Audio, Microphone, ASR, TTS Components (NOT VERIFIED - NONE EXIST)

**Search Results:**

- "audio|speech|voice|microphone|sound" matches: 28 files (all text references)
- No audio files found
- No audio processing code found
- No ASR model found
- No TTS model found
- No microphone capture code found

**Classification:** VERIFIED NOT EXISTENT

---

## 3. Multi-Model Architecture Proposal

### Current Multi-Model Foundation (VERIFIED)

**Existing Components:**

1. **Model Registry** (`model_registry.py`) - Central registry with metadata
2. **Model Router** (`model_router.py`) - Language detection and intent routing
3. **Specialist Routing** - Core-02 (reasoning), Core-03 (math), Core-04 (knowledge)
4. **Fallback Mechanism** - Core-01 primary, Medium legacy fallback
5. **SHA-256 Validation** - Checkpoint integrity verification

**Classification:** VERIFIED - Foundation exists

### Proposed Model Interface (PROPOSED)

**Current State:** Each model loaded via specific loader (core01, nexus_sft, medium)

**Proposed Enhancement:** Standardize interface

```python
class NexusAIModel(ABC):
    @abstractmethod
    def generate(self, prompt: str, max_tokens: int) -> str:
        pass

    @abstractmethod
    def get_capabilities(self) -> ModelCapabilities:
        pass

    @abstractmethod
    def get_resource_requirements(self) -> ResourceRequirements:
        pass
```

**Benefits:**

- Consistent interface across all models
- Easier model addition
- Resource-aware routing

**Classification:** PROPOSED

### Proposed Model Registry Enhancement (PROPOSED)

**Current State:** MODEL_DEFS dictionary with static metadata

**Proposed Enhancement:** Dynamic registry with runtime status

```python
class ModelRegistry:
    def register_model(self, model_id: str, model_def: ModelDef):
        pass

    def get_available_models(self) -> List[str]:
        pass

    def get_model_by_capability(self, capability: str) -> Optional[str]:
        pass

    def get_model_by_resource_constraint(self, max_ram_mb: int) -> Optional[str]:
        pass

    def load_model(self, model_id: str) -> NexusAIModel:
        pass

    def unload_model(self, model_id: str):
        pass
```

**Benefits:**

- Dynamic model loading/unloading
- Capability-based selection
- Resource-aware routing
- Lazy loading

**Classification:** PROPOSED

### Proposed Model Router Enhancement (PROPOSED)

**Current State:** Regex-based intent classification with hard-coded model mapping

**Proposed Enhancement:** Task-based routing with model capabilities

```python
class ModelRouter:
    def route(self, message: str, context: ConversationContext) -> RoutingDecision:
        # 1. Detect language
        # 2. Classify intent/task
        # 3. Evaluate context
        # 4. Check resource constraints
        # 5. Select best available model
        # 6. Return routing decision
        pass
```

**Routing Strategy:**

- Task type → capability requirement
- Resource constraints → model selection
- Fallback chain → primary → secondary → fallback
- Multi-model ensemble → weighted voting (future)

**Classification:** PROPOSED

### Proposed Model Fallback (PROPOSED)

**Current State:** Core-01 primary, Medium legacy fallback

**Proposed Enhancement:** Multi-level fallback chain

```
Task → Specialized Model (Core-02/03/04)
    ↓ if unavailable
Primary Model (Core-01)
    ↓ if unavailable
Generic Model (Future Nexus-2)
    ↓ if unavailable
Legacy Fallback (Medium)
    ↓ if unavailable
Error message (no models available)
```

**Benefits:**

- Graceful degradation
- No crashes on model unavailability
- Clear error messages

**Classification:** PROPOSED

### Future Expansion (PROPOSED)

**Planned Model Families:**

- Nexus 1 (Core-01) - Initial lightweight model (EXISTS)
- Nexus 2 - More capable conversational model (PLANNED - Core-05)
- Nexus 3 - Advanced reasoning model (FUTURE)
- Nexus 4 - Specialized model (FUTURE)

**Addition Process:**

1. Train model with new architecture or weights
2. Create checkpoint with SHA-256
3. Register in model_registry.py
4. Add routing rules in model_router.py
5. No changes to frontend required

**Classification:** PROPOSED

---

## 4. Unified Conversation Engine Proposal

### Current Conversation State (PARTIALLY VERIFIED)

**Existing Components:**

- ConversationContext.tsx (React context)
- ConversationManager (TypeScript)
- Database-based conversation storage (Neon PostgreSQL)
- In-memory context for session-only history

**Limitations:**

- Voice not integrated
- No unified text+voice pipeline
- Session-only context (not persistent)

**Classification:** PARTIALLY VERIFIED

### Proposed Unified Conversation Engine (PROPOSED)

**Architecture:**

```
┌─────────────────────────────────────────────────────────┐
│             Unified Conversation Engine                  │
├─────────────────────────────────────────────────────────┤
│  Input Layer:                                           │
│  - Text Input (Chat UI)                                 │
│  - ASR Transcription (Voice UI)                          │
├─────────────────────────────────────────────────────────┤
│  Processing Layer:                                       │
│  - Language Detection                                    │
│  - Intent Classification                                 │
│  - Context Management (persistent)                       │
│  - Model Routing                                         │
├─────────────────────────────────────────────────────────┤
│  Model Layer:                                            │
│  - Model Registry                                       │
│  - Model Loader/Unloader                                 │
│  - Inference Engine                                     │
├─────────────────────────────────────────────────────────┤
│  Output Layer:                                          │
│  - Text Response (Chat UI)                               │
│  - TTS Audio (Voice UI)                                 │
│  - Streaming Response (future)                           │
└─────────────────────────────────────────────────────────┘
```

**Interface:**

```typescript
interface UnifiedConversationEngine {
  // Input
  submitTextInput(conversationId: string, message: string): Promise<Response>;
  submitVoiceInput(conversationId: string, audioBlob: Blob): Promise<Response>;

  // State
  getConversationContext(conversationId: string): ConversationContext;
  updateConversationContext(conversationId: string, context: Partial<Context>): void;

  // Lifecycle
  startConversation(): string;
  endConversation(conversationId: string): void;

  // Cancellation
  cancelPendingRequest(conversationId: string): void;
}
```

**Benefits:**

- Single conversation engine for text and voice
- Persistent context across sessions
- Streaming support (future)
- Cancellation support
- No duplicate conversation systems

**Classification:** PROPOSED

### Backend Implementation (PROPOSED)

**Location:** `packages/ai-core/ml-service/conversation_engine.py`

**Responsibilities:**

- Unified input processing (text + ASR)
- Context persistence (database)
- Model routing orchestration
- Response handling (text + TTS)
- Cancellation and error handling

**Classification:** PROPOSED

### Frontend Integration (PROPOSED)

**Chat Interface:**

- Uses UnifiedConversationEngine for text
- Transmits to backend
- Receives text response
- No changes required for current text-only mode

**Voice Interface (future):**

- Uses UnifiedConversationEngine for voice
- Captures audio
- Transmits to backend
- Receives text response + TTS audio
- Plays audio

**Classification:** PROPOSED

---

## 5. ASR and TTS Development Strategy

### Current Status (VERIFIED NOT EXISTENT)

**ASR:** NOT EXISTENT
**TTS:** NOT EXISTENT
**Audio Processing:** NOT EXISTENT

**Classification:** VERIFIED NOT EXISTENT

### ASR Development Strategy (PROPOSED)

**Phase 1: Research and Architecture Selection (Weeks 1-2)**

- Research ASR architectures (CTC, Transformer, Conformer, Whisper-style)
- Evaluate dataset requirements (500-1000 hours speech)
- Verify dataset licensing (Bengali, English, Banglish)
- Select initial architecture (CTC for simplicity)

**Phase 2: Dataset Acquisition (Weeks 3-8)**

- Acquire Bengali speech datasets (OpenSLR, Mozilla Common Voice)
- Acquire English speech datasets (LibriSpeech, Common Voice)
- Verify commercial use licenses
- Preprocess and normalize audio
- Create training/validation/test splits

**Phase 3: Model Training (Weeks 9-20)**

- Implement ASR model architecture
- Train initial model (CTC-based, ~50M params)
- Evaluate performance (WER targets: <30% initial, <10% vision)
- Iterate on architecture and data

**Phase 4: Integration (Weeks 21-24)**

- Integrate ASR into ML service
- Create ASR endpoint
- Test with real audio input
- Optimize for low latency

**Hardware Requirements:**

- GPU: NVIDIA RTX 3080 (24GB VRAM) minimum
- RAM: 32GB
- Storage: 200GB for datasets

**Current Hardware Feasibility:** NOT FEASIBLE (8GB RAM, no CUDA GPU)

**Classification:** PROPOSED - Hardware upgrade required

### TTS Development Strategy (PROPOSED)

**Phase 1: Research and Architecture Selection (Weeks 1-2)**

- Research TTS architectures (Tacotron 2, VITS, FastSpeech)
- Evaluate dataset requirements (20-50 hours speech)
- Verify dataset licensing (Bengali, English)
- Select initial architecture (Tacotron 2 for simplicity)

**Phase 2: Dataset Acquisition (Weeks 3-6)**

- Acquire Bengali speech datasets (LDC, custom recording)
- Acquire English speech datasets (LJSpeech, LibriTTS)
- Verify commercial use licenses
- Preprocess and normalize audio
- Create training/validation/test splits

**Phase 3: Model Training (Weeks 7-16)**

- Implement TTS model architecture (encoder + vocoder)
- Train initial model (Tacotron 2, ~50M params)
- Evaluate performance (MOS targets: 3.5/5 initial, 4.5/5 vision)
- Iterate on architecture and data

**Phase 4: Integration (Weeks 17-20)**

- Integrate TTS into ML service
- Create TTS endpoint
- Test with real text input
- Optimize for low latency

**Hardware Requirements:**

- GPU: NVIDIA RTX 3080 (24GB VRAM) minimum
- RAM: 32GB
- Storage: 100GB for datasets

**Current Hardware Feasibility:** NOT FEASIBLE (8GB RAM, no CUDA GPU)

**Classification:** PROPOSED - Hardware upgrade required

### Independent ASR/TTS Requirement (VERIFIED)

**Non-Negotiable:**

- No external ASR APIs (Google, OpenAI, etc.)
- No external TTS APIs (ElevenLabs, etc.)
- No cloud speech services
- NexusAI-owned models only
- Local inference

**Classification:** VERIFIED - Independent development required

---

## 6. Future Multiple-Voice Strategy

### Current Status (VERIFIED NOT EXISTENT)

**Voice Profiles:** NOT EXISTENT
**Voice Selection:** NOT EXISTENT
**Voice Configuration:** NOT EXISTENT

**Classification:** VERIFIED NOT EXISTENT

### Proposed Voice Profile Architecture (PROPOSED)

**Voice Profile Schema:**

```typescript
interface VoiceProfile {
  id: string;
  name: string;
  language: 'bengali' | 'english' | 'bilingual';
  gender?: 'male' | 'female' | 'neutral';
  speakingSpeed: number; // 0.5 to 2.0
  pitch: number; // 0.5 to 2.0
  modelId: string; // TTS model to use
  isCustom: boolean;
  requiresConsent: boolean;
}
```

**Voice Profile Registry:**

```python
class VoiceProfileRegistry:
    def register_profile(self, profile: VoiceProfile):
        pass

    def get_profile(self, profile_id: str) -> VoiceProfile:
        pass

    def get_profiles_by_language(self, language: str) -> List[VoiceProfile]:
        pass

    def set_default_profile(self, user_id: str, profile_id: str):
        pass
```

**Classification:** PROPOSED

### Future Capabilities (PROPOSED)

**Phase 1: Basic Voice Selection (Weeks 1-4)**

- Implement 2-3 predefined voice profiles
- Bengali voice
- English voice
- Settings UI for voice selection
- Store user preference

**Phase 2: Voice Customization (Weeks 5-8)**

- Speaking speed adjustment
- Pitch adjustment
- Voice selection per conversation

**Phase 3: Advanced Voice Features (Weeks 9-12)**

- Multiple speaking styles (formal, casual, etc.)
- Custom voice creation (with consent)
- Voice cloning (with explicit consent)

**Hardware Requirements:** None (frontend + TTS model)

**Classification:** PROPOSED

### Voice Profile Independence (VERIFIED)

**Requirement:** Voice profiles must be independent of the core reasoning model

**Architecture:**

- TTS model separate from reasoning model
- Voice profile selection does not affect routing
- Changing TTS model does not require Core replacement

**Classification:** VERIFIED - Independence by design

---

## 7. 2050-Style UI Architecture Proposal

### Current Status (VERIFIED NOT EXISTENT)

**Visual Components:** NOT EXISTENT
**Animation System:** NOT EXISTENT
**2050 Universe:** NOT EXISTENT

**Classification:** VERIFIED NOT EXISTENT

### Proposed Visual Architecture (PROPOSED)

**Technology Stack:**

- WebGL + Three.js (primary)
- Canvas 2D (fallback for low-end)
- WebGPU (future, when available)

**Visual Components:**

1. **Central Cosmic Energy Sphere**
   - Animated central orb
   - Reacts to application state
   - Pulsing effects

2. **Thousands of Miniature Galaxies**
   - GPU instancing for performance
   - Independent orbital paths
   - Varied speeds and directions

3. **Particle Layers**
   - Multiple depth layers
   - Particle systems
   - Nebula-like lighting

4. **Deep-Space Background**
   - Dark background with depth
   - Cinematic movement

**Classification:** PROPOSED

### Five Animation States (PROPOSED)

**State 1: IDLE UNIVERSE**

- Galaxies rotate slowly
- Particles move continuously
- Central sphere calm
- Peaceful, alive feeling

**State 2: LISTENING**

- Cosmic particles react to audio
- Central sphere pulses with voice intensity
- Galaxy movement more active
- Microphone input visualization

**State 3: THINKING**

- Energy moves between galaxy clusters
- Central sphere brighter
- Particle movement dynamic
- Processing indicator

**State 4: SPEAKING**

- Cosmic waves expand from central sphere
- Universe reacts to TTS audio
- Visual sync with speech
- Audio-reactive animation

**State 5: INTERRUPTION**

- Current animation stops immediately
- Return to listening state
- New user speech activates listening
- Seamless transition

**Classification:** PROPOSED

### Adaptive Quality Levels (PROPOSED)

**Low Quality (1,000 particles, Canvas 2D, 30 FPS)**

- Target: Intel HD Graphics 4400, 8GB RAM
- Acceptable for low-end hardware

**Medium Quality (5,000 particles, WebGL, 60 FPS)**

- Target: GTX 1060 or better, 8GB RAM
- Good balance of performance and visuals

**High Quality (20,000 particles, WebGL + post-processing, 60 FPS)**

- Target: RTX 3060 or better, 16GB RAM
- Best visual experience

**Auto-Detection:**

- Detect GPU capabilities
- Detect available RAM
- Select appropriate quality level
- Allow manual override in settings

**Classification:** PROPOSED

### Performance Constraints (VERIFIED)

**Requirement:** Visuals must not interfere with audio processing or AI inference

**Strategy:**

- Adaptive quality levels
- GPU instancing for efficiency
- Frame rate throttling if needed
- Resource budget enforcement
- Prioritize audio/AI over visuals

**Classification:** VERIFIED - Performance priority established

---

## 8. Hardware and Storage Considerations

### Current Hardware (VERIFIED)

| Component | Specification                                | Status   |
| --------- | -------------------------------------------- | -------- |
| CPU       | Intel i3-4130, 2 cores, 4 threads, 3.4GHz    | VERIFIED |
| RAM       | 8GB total                                    | VERIFIED |
| GPU       | Intel HD Graphics 4400 (integrated, no CUDA) | VERIFIED |
| Storage   | 119GB total, 1.6GB free on C:                | VERIFIED |
| Python    | 3.14.6                                       | VERIFIED |
| PyTorch   | 2.14.1+cpu (no CUDA)                         | VERIFIED |
| Node.js   | v24.15.0                                     | VERIFIED |

**Classification:** VERIFIED

### Resource Requirements by Phase

**Phase 0: Stabilization (Current)**

- RAM: 8GB (sufficient)
- GPU: Not required
- Storage: 20GB free (cleanup required)
- Status: FEASIBLE

**Phase 1: Multi-Model Foundation**

- RAM: 8GB (sufficient with optimization)
- GPU: Not required
- Storage: 30GB free
- Status: FEASIBLE

**Phase 2: Model Improvements**

- RAM: 16GB minimum (8GB insufficient)
- GPU: RTX 3060 recommended
- Storage: 50GB free
- Status: NOT FEASIBLE without upgrade

**Phase 3: ASR Development**

- RAM: 32GB (8GB insufficient)
- GPU: RTX 3080 minimum
- Storage: 200GB free
- Status: NOT FEASIBLE without upgrade

**Phase 4: TTS Development**

- RAM: 32GB (8GB insufficient)
- GPU: RTX 3080 minimum
- Storage: 100GB free
- Status: NOT FEASIBLE without upgrade

**Phase 5: 2050 Universe Visuals**

- RAM: 8GB (sufficient for low quality)
- GPU: Recommended for medium/high quality
- Storage: 10GB free
- Status: PARTIALLY FEASIBLE

**Classification:** VERIFIED - Hardware constraints identified

### Storage Strategy (PROPOSED)

**Immediate:**

- Clear C: drive (free up to 20GB)
- Move datasets to D: drive if available
- Clean temporary files

**Short-Term:**

- External storage for datasets (500GB+)
- Cloud storage for backup

**Long-Term:**

- Dedicated SSD for datasets (1TB+)
- Backup strategy for checkpoints

**Classification:** PROPOSED

---

## 9. Implementation Phases

### Phase 0: Current Project Stabilization

**Status:** IN PROGRESS
**Objective:** Fix current application issues

**Prerequisites:** None
**Deliverables:**

- Verified Homepage functionality
- Verified Chat functionality
- Verified New Chat functionality
- Verified conversation isolation
- Storage cleanup (20GB free)

**Hardware Requirements:** None
**Risks:** Authentication blocker for browser testing
**Estimated Duration:** 1-2 weeks

**Acceptance Criteria:**

- All UI issues verified and fixed
- Browser tests pass
- Storage cleaned up

---

### Phase 1: Multi-Model Foundation

**Status:** NOT STARTED
**Objective:** Establish extensible multi-model architecture

**Prerequisites:** Phase 0 complete
**Deliverables:**

- Standardized model interface (NexusAIModel)
- Enhanced model registry (dynamic loading/unloading)
- Enhanced model router (capability-based routing)
- Model fallback chain
- Resource-aware routing

**Hardware Requirements:** 8GB RAM (current sufficient)
**Risks:** None
**Estimated Duration:** 4-6 weeks

**Acceptance Criteria:**

- Models can be added without rebuilding frontend
- Dynamic loading/unloading works
- Resource-aware routing functional
- Fallback chain tested

---

### Phase 2: Unified Conversation Engine

**Status:** NOT STARTED
**Objective:** Create unified engine for text and voice

**Prerequisites:** Phase 1 complete
**Deliverables:**

- UnifiedConversationEngine backend
- Persistent context (database migration to local)
- Streaming response support (foundation)
- Cancellation support
- Frontend integration

**Hardware Requirements:** 8GB RAM (current sufficient)
**Risks:** Database migration complexity
**Estimated Duration:** 4-6 weeks

**Acceptance Criteria:**

- Text and voice use same engine
- Context persistent across sessions
- Cancellation works
- No duplicate conversation systems

---

### Phase 3: Model Improvements

**Status:** NOT STARTED
**Objective:** Improve model training and capabilities

**Prerequisites:** Phase 2 complete, hardware upgrade (16GB RAM + GPU)
**Deliverables:**

- Core-01 Run4/Run5 SFT (chat-capable)
- Core-02/03/04 retraining (deduplicated data)
- Dataset V5 construction
- Core-05 implementation
- Improved evaluation

**Hardware Requirements:** 16GB RAM, RTX 3060 GPU
**Risks:** Hardware dependency, dataset quality
**Estimated Duration:** 8-12 weeks

**Acceptance Criteria:**

- At least one working conversational model
- Improved reasoning/math/knowledge
- Dataset V5 constructed
- Core-05 trained

---

### Phase 4: ASR Research and Prototype

**Status:** NOT STARTED
**Objective:** Research and create ASR prototype

**Prerequisites:** Phase 3 complete, hardware upgrade (32GB RAM + RTX 3080)
**Deliverables:**

- ASR architecture research
- Dataset acquisition and licensing
- ASR prototype (CTC-based)
- Performance benchmarks
- ML service integration

**Hardware Requirements:** 32GB RAM, RTX 3080 GPU, 200GB storage
**Risks:** Dataset licensing, hardware dependency
**Estimated Duration:** 8-12 weeks

**Acceptance Criteria:**

- ASR demonstrates speech recognition
- Bengali/English recognition functional
- Benchmarks established
- Integrated into ML service

---

### Phase 5: TTS Research and Prototype

**Status:** NOT STARTED
**Objective:** Research and create TTS prototype

**Prerequisites:** Phase 4 complete, hardware upgrade (32GB RAM + RTX 3080)
**Deliverables:**

- TTS architecture research
- Dataset acquisition and licensing
- TTS prototype (Tacotron 2)
- Performance benchmarks
- ML service integration

**Hardware Requirements:** 32GB RAM, RTX 3080 GPU, 100GB storage
**Risks:** Dataset licensing, hardware dependency
**Estimated Duration:** 8-12 weeks

**Acceptance Criteria:**

- TTS demonstrates speech generation
- Bengali/English generation functional
- Benchmarks established
- Integrated into ML service

---

### Phase 6: Live Voice Integration

**Status:** NOT STARTED
**Objective:** Integrate ASR and TTS into voice system

**Prerequisites:** Phase 4 and 5 complete
**Deliverables:**

- Audio processing engine
- Voice session manager
- ASR integration
- TTS integration
- Audio capture (MediaDevices API)
- Audio playback (Web Audio API)
- Voice Activity Detection

**Hardware Requirements:** GPU recommended (RTX 3060+), 16GB RAM
**Risks:** Browser compatibility, audio latency
**Estimated Duration:** 6-8 weeks

**Acceptance Criteria:**

- Voice-to-speech works locally
- No external dependencies
- Latency acceptable
- Browser compatibility verified

---

### Phase 7: Voice Profile System

**Status:** NOT STARTED
**Objective:** Implement multiple voice profiles

**Prerequisites:** Phase 6 complete
**Deliverables:**

- Voice profile registry
- 2-3 predefined voices
- Settings UI for voice selection
- Speaking speed/pitch adjustment
- User preference storage

**Hardware Requirements:** None (frontend + TTS model)
**Risks:** None
**Estimated Duration:** 4-6 weeks

**Acceptance Criteria:**

- Multiple voices available
- Voice selection functional
- Customization works
- User preferences stored

---

### Phase 8: 2050 Universe Visuals

**Status:** NOT STARTED
**Objective:** Implement futuristic visual experience

**Prerequisites:** Phase 7 complete
**Deliverables:**

- Universe renderer (Three.js + WebGL)
- Five animation states
- Audio-visual reactivity
- Adaptive quality levels
- Desktop and mobile layouts

**Hardware Requirements:** GPU recommended, 8GB RAM (low quality)
**Risks:** Performance on low-end hardware
**Estimated Duration:** 6-8 weeks

**Acceptance Criteria:**

- Visuals render correctly
- Performance acceptable on target hardware
- Audio-visual sync functional
- All animation states working

---

### Phase 9: Performance, Security, and Testing

**Status:** NOT STARTED
**Objective:** Comprehensive testing and validation

**Prerequisites:** Phase 8 complete
**Deliverables:**

- Performance benchmarks
- Security audit
- Privacy audit
- Offline functionality verification
- Browser compatibility testing
- User acceptance testing

**Hardware Requirements:** Multi-device testing
**Risks:** None
**Estimated Duration:** 4-6 weeks

**Acceptance Criteria:**

- All tests pass
- Performance targets met
- Security and privacy requirements met
- Browser compatibility verified

---

## 10. Risks and Unresolved Questions

### Critical Risks

**RISK 1: Hardware Constraints**

- Severity: CRITICAL
- Impact: Phases 3-5 not feasible without upgrades
- Current: 8GB RAM, no CUDA GPU, 1.6GB free storage
- Required: 32GB RAM, RTX 3080 GPU, 200GB storage
- Mitigation: Hardware upgrade required (~$850-1100)

**RISK 2: Dataset Licensing**

- Severity: HIGH
- Impact: Cannot use datasets for commercial use
- ASR/TTS datasets require commercial use verification
- Mitigation: Early verification, custom data collection

**RISK 3: Model Training Quality**

- Severity: HIGH
- Impact: Models may not meet quality targets
- Current models are undertrained
- Mitigation: More training data, better training (requires hardware)

**RISK 4: Authentication Blocker**

- Severity: MEDIUM
- Impact: Cannot verify fixes with browser testing
- Playwright shows no authenticated session
- Mitigation: Manual browser testing by user

### Unresolved Questions

**QUESTION 1: Timeline**

- How long to complete all phases?
- Estimate: 40-60 weeks (10-15 months) with parallelization
- Estimate: 30-40 weeks (7-10 months) with parallelization + hardware

**QUESTION 2: Budget**

- Cost of hardware upgrades?
- Estimate: $850-1100 for RAM + GPU + storage
- Cost of cloud training?
- Estimate: $60-5,700 for Colab/AWS/GCP

**QUESTION 3: Dataset Acquisition**

- Which datasets are commercially usable?
- Research required in Phase 4/5
- Custom data collection may be necessary

**QUESTION 4: Browser Compatibility**

- Will audio APIs work on all target browsers?
- MediaDevices API support varies
- Web Audio API support varies
- Mitigation: Progressive enhancement, fallbacks

---

## 11. Exact Files Requiring Modification

### Phase 0: Stabilization

**Files to Modify:**

- `apps/web/app/page.tsx` (already modified, verify)
- `apps/web/app/components/ChatInterface.tsx` (already modified, verify)
- `apps/web/app/components/useConversationManager.ts` (verify)
- `apps/web/app/components/ConversationContext.tsx` (verify)

**New Files:** None

### Phase 1: Multi-Model Foundation

**Files to Modify:**

- `packages/ai-core/ml-service/model_registry.py` (enhance)
- `packages/ai-core/ml-service/model_router.py` (enhance)
- `packages/ai-core/nexus_core.py` (add interface)

**New Files:**

- `packages/ai-core/ml-service/model_interface.py` (NexusAIModel interface)
- `packages/ai-core/ml-service/model_capabilities.py` (ModelCapabilities dataclass)
- `packages/ai-core/ml-service/resource_requirements.py` (ResourceRequirements dataclass)

### Phase 2: Unified Conversation Engine

**Files to Modify:**

- `packages/ai-core/ml-service/main.py` (integrate conversation engine)
- `apps/web/lib/backend-conversation.ts` (update for unified engine)
- `apps/web/app/components/ConversationContext.tsx` (enhance)

**New Files:**

- `packages/ai-core/ml-service/conversation_engine.py` (UnifiedConversationEngine)
- `packages/ai-core/ml-service/context_manager.py` (ContextManager)
- `apps/web/lib/unified-conversation.ts` (TypeScript interface)

### Phase 3: Model Improvements

**Files to Modify:**

- `packages/ai-core/data/` (dataset builders)
- `packages/ai-core/core01/training.py` (training scripts)
- `packages/ai-core/models/nexusai_core_05/` (new Core-05)

**New Files:**

- `packages/ai-core/data/build_unified_conv_v5.py` (dataset builder)
- `packages/ai-core/models/nexusai_core_05/config/model_config.py` (Core-05 config)
- `packages/ai-core/core01/run4_training.py` (Core-01 Run4 training)
- `packages/ai-core/core01/run5_sft.py` (Core-01 Run5 SFT)

### Phase 4: ASR Development

**Files to Modify:**

- `packages/ai-core/ml-service/main.py` (add ASR endpoint)

**New Files:**

- `packages/ai-core/asr/` (new ASR module)
- `packages/ai-core/asr/model.py` (ASR model architecture)
- `packages/ai-core/asr/training.py` (ASR training)
- `packages/ai-core/asr/inference.py` (ASR inference)
- `packages/ai-core/data/asr_datasets/` (ASR datasets)

### Phase 5: TTS Development

**Files to Modify:**

- `packages/ai-core/ml-service/main.py` (add TTS endpoint)

**New Files:**

- `packages/ai-core/tts/` (new TTS module)
- `packages/ai-core/tts/model.py` (TTS model architecture)
- `packages/ai-core/tts/training.py` (TTS training)
- `packages/ai-core/tts/inference.py` (TTS inference)
- `packages/ai-core/data/tts_datasets/` (TTS datasets)

### Phase 6: Live Voice Integration

**Files to Modify:**

- `apps/web/app/components/` (add voice components)
- `apps/web/lib/` (add voice utilities)

**New Files:**

- `apps/web/app/components/VoiceInterface.tsx` (voice UI)
- `apps/web/app/components/AudioCapture.tsx` (audio capture)
- `apps/web/app/components/AudioPlayback.tsx` (audio playback)
- `apps/web/lib/voice-session.ts` (voice session manager)
- `apps/web/lib/audio-processor.ts` (audio processing)

### Phase 7: Voice Profile System

**Files to Modify:**

- `apps/web/app/components/Settings.tsx` (add voice settings)
- `packages/ai-core/ml-service/main.py` (add voice profile endpoints)

**New Files:**

- `packages/ai-core/ml-service/voice_profile_registry.py` (VoiceProfileRegistry)
- `apps/web/lib/voice-profiles.ts` (voice profile utilities)
- `apps/web/app/components/VoiceSettings.tsx` (voice settings UI)

### Phase 8: 2050 Universe Visuals

**Files to Modify:**

- `apps/web/app/page.tsx` (add universe renderer)
- `apps/web/app/components/ChatInterface.tsx` (add visual states)

**New Files:**

- `apps/web/app/components/UniverseRenderer.tsx` (Three.js renderer)
- `apps/web/app/components/GalaxySystem.tsx` (galaxy system)
- `apps/web/app/components/ParticleSystem.tsx` (particle system)
- `apps/web/app/components/CentralSphere.tsx` (central sphere)
- `apps/web/lib/visual-states.ts` (visual state management)

### Phase 9: Testing

**Files to Modify:**

- `tests/` (add new tests)
- `packages/ai-core/evaluation/` (add new evaluations)

**New Files:**

- `tests/browser/voice-verification.spec.ts` (voice tests)
- `tests/browser/visual-verification.spec.ts` (visual tests)
- `packages/ai-core/evaluation/asr_evaluation.py` (ASR evaluation)
- `packages/ai-core/evaluation/tts_evaluation.py` (TTS evaluation)

---

## 12. Final Engineering Goal

**Today's small NexusAI model can begin the journey:**

- Core-01 through Core-04 provide foundation
- Model registry and routing established
- Deterministic handlers for common intents
- Hybrid system works for basic tasks

**Tomorrow's larger NexusAI models can improve its intelligence:**

- Multi-model architecture foundation allows easy addition
- Model interface standardization enables swapping
- Unified conversation engine preserves context
- Resource-aware routing optimizes performance

**Future independently developed ASR and TTS models can improve its ability to listen and speak:**

- ASR and TTS development strategy defined
- Voice profile system planned
- Live voice integration path clear
- No external AI dependencies

**The Live Chat, Live Voice, model routing, voice selection, and futuristic interface must evolve together through stable modular architecture without locking NexusAI into today's model limitations.**

**NexusAI must remain its own AI brain, independently developed, locally controllable, extensible, and ready for long-term growth.**

---

## Classification Summary

| Area                        | Classification                              |
| --------------------------- | ------------------------------------------- |
| Current Model Status        | VERIFIED                                    |
| Existing Chat Capability    | VERIFIED                                    |
| Existing Voice Capability   | VERIFIED NOT EXISTENT                       |
| Multi-Model Foundation      | VERIFIED (exists) / PROPOSED (enhancements) |
| Unified Conversation Engine | PARTIALLY VERIFIED / PROPOSED               |
| ASR Development Strategy    | PROPOSED (not feasible on current hardware) |
| TTS Development Strategy    | PROPOSED (not feasible on current hardware) |
| Multiple-Voice Strategy     | PROPOSED                                    |
| 2050-Style UI Architecture  | PROPOSED                                    |
| Hardware Constraints        | VERIFIED (critical blocker)                 |
| Implementation Phases       | PROPOSED                                    |

---

**Report Completed:** 2026-11-20
**Status:** AWAITING USER APPROVAL
**No Code Modified:** This was a READ-ONLY audit
**Next Action:** User review and approval to proceed with Phase 0 (stabilization) or hardware upgrades
