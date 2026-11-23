# NexusAI Live Voice Architecture Decisions

**Date:** 2026-11-20
**Document Type:** Architectural Decision Record
**Status:** PROPOSED (READ-ONLY Planning Document)

---

## Decision 1: Complete Independence from External AI Services

**Decision:** NexusAI will use only its own trained models for speech recognition and voice generation.

**Status:** NON-NEGOTIABLE (Core Principle)

**Rationale:**

- Maintain complete control over AI intelligence
- No dependency on external API billing
- No external service outages
- Privacy protection (no external data transmission)
- Competitive advantage

**Alternatives Considered:**

- OpenAI Whisper for ASR (REJECTED - external dependency)
- Google Cloud Speech-to-Text (REJECTED - external dependency)
- ElevenLabs for TTS (REJECTED - external dependency)

**Consequences:**

- Must train own ASR model (significant effort)
- Must train own TTS model (significant effort)
- Longer development timeline
- Higher upfront cost
- Long-term independence

---

## Decision 2: ASR Architecture - CTC-based Initially

**Decision:** Start with CTC-based ASR, migrate to Transformer-based later.

**Status:** PROPOSED

**Rationale:**

- CTC simpler to implement
- Faster training
- Lower computational cost
- Proven baseline performance
- Easier to debug

**Alternatives Considered:**

- Transformer-based (Conformer) from start (REJECTED - too complex initially)
- Hybrid approach (REJECTED - too complex)

**Consequences:**

- Lower accuracy initially
- Future migration effort
- Acceptable for initial version

---

## Decision 3: TTS Architecture - Tacotron 2 Initially

**Decision:** Start with Tacotron 2, migrate to VITS later.

**Status:** PROPOSED

**Rationale:**

- Tacotron 2 proven architecture
- Good quality baseline
- Well-documented
- Griffin-Lim vocoder simple

**Alternatives Considered:**

- VITS from start (REJECTED - too complex initially)
- WaveNet (REJECTED - too computationally expensive)

**Consequences:**

- Lower quality initially
- Two-stage pipeline (encoder + vocoder)
- Future migration effort

---

## Decision 4: Audio Processing - Browser-Native Where Possible

**Decision:** Use browser-native audio APIs (MediaDevices, Web Audio API, WebRTC VAD).

**Status:** PROPOSED

**Rationale:**

- No audio processing on browser
- Lower bandwidth usage
- Better performance
- Standard APIs with wide support

**Alternatives Considered:**

- All audio processing in Python (REJECTED - higher latency)
- WebAssembly-based processing (REJECTED - complexity)

**Consequences:**

- Browser dependency on API support
- Fallback needed for older browsers

---

## Decision 5: Voice Session Manager - Single Shared Instance

**Decision:** Use one shared VoiceSessionManager across Homepage and Chat.

**Status:** PROPOSED

**Rationale:**

- Prevents duplicate sessions
- Consistent state management
- Easier resource cleanup
- Simpler architecture

**Alternatives Considered:**

- Separate managers for Homepage and Chat (REJECTED - complexity, duplicate sessions)

**Consequences:**

- Requires careful state management
- Single point of failure (mitigated by error handling)

---

## Decision 6: Visual Engine - Three.js with GPU Instancing

**Decision:** Use Three.js with GPU instancing for performance.

**Status:** PROPOSED

**Rationale:**

- Proven WebGL library
- GPU instancing enables thousands of objects
- Good performance on modern hardware
- Fallback to Canvas 2D for low-end

**Alternatives Considered:**

- Pure Canvas 2D (REJECTED - poor performance with many objects)
- WebGPU from start (REJECTED - limited browser support)

**Consequences:**

- WebGL dependency
- Fallback needed for older browsers
- Performance varies by hardware

---

## Decision 7: Adaptive Quality Levels

**Decision:** Implement adaptive quality based on device capabilities.

**Status:** PROPOSED

**Rationale:**

- Support low-end devices
- Support mobile devices
- Optimize for different hardware
- User experience consistency

**Alternatives Considered:**

- Single high-quality setting (REJECTED - excludes low-end devices)
- Manual quality selection only (REJECTED - poor UX)

**Consequences:**

- Increased testing complexity
- Quality detection logic needed

---

## Decision 8: Audio Retention - No Permanent Storage by Default

**Decision:** Default to no permanent audio storage.

**Status:** PROPOSED

**Rationale:**

- Privacy by default
- User control
- Minimal data retention
- Legal compliance

**Alternatives Considered:**

- Permanent storage by default (REJECTED - privacy concern)
- Mandatory storage (REJECTED - privacy concern)

**Consequences:**

- User must opt-in for storage
- Limited analytics capability

---

## Decision 9: Interruption - User Speech Has Priority

**Decision:** User speech always interrupts AI speech.

**Status:** PROPOSED

**Rationale:**

- Natural conversation flow
- User control
- Better UX

**Alternatives Considered:**

- No interruption (REJECTED - poor UX)
- AI has priority (REJECTED - poor UX)

**Consequences:**

- State management complexity
- Audio cleanup complexity

---

## Decision 10: Hybrid Mode - Voice and Text in Same Conversation

**Decision:** Allow voice and text in same conversation.

**Status:** PROPOSED

**Rationale:**

- Flexibility for users
- Seamless mode switching
- Better UX

**Alternatives Considered:**

- Separate voice-only conversations (REJECTED - UX fragmentation)
- Voice or text only (REJECTED - inflexible)

**Consequences:**

- UI complexity
- Message rendering complexity

---

## Classification

| Decision                        | Classification |
| ------------------------------- | -------------- |
| Complete Independence           | NON-NEGOTIABLE |
| ASR Architecture (CTC)          | PROPOSED       |
| TTS Architecture (Tacotron 2)   | PROPOSED       |
| Browser-Native Audio            | PROPOSED       |
| Shared Session Manager          | PROPOSED       |
| Three.js + GPU Instancing       | PROPOSED       |
| Adaptive Quality                | PROPOSED       |
| No Permanent Storage by Default | PROPOSED       |
| User Interruption Priority      | PROPOSED       |
| Hybrid Mode                     | PROPOSED       |

---

**Architecture Decisions Document Completed:** 2026-11-20
**Next Phase:** Hardware and Compute Plan
