# NexusAI Live Voice & Developer Platform Implementation Plan

**Date:** 2026-11-22
**Type:** Implementation Plan
**Status:** PRE-IMPLEMENTATION
**Based On:** Repository Inspection

---

## 1. Initial Repository Inspection

### 1.1 Existing Architecture

**Applications:**
- `apps/web` - Next.js 15 / React 19 web application
- `apps/api` - Fastify API server (port 4000)
- `apps/worker` - Background worker service

**Packages:**
- `packages/ai-core` - AI Core with ML service, models, tokenizers
- `packages/database-core` - Database client
- `packages/auth-core` - Authentication logic

**Current Navigation (Sidebar.tsx):**
- Home
- Explore
- Library
- History
- Chat
- Scheduled (Tomorrow section)
- Pinned (Tomorrow section)

**Current Settings Sections (Settings.tsx):**
- Account & Profile
- Appearance
- AI & Chat Preferences
- Privacy & Security
- Notifications
- About & Support

### 1.2 Existing Components Analysis

**VoiceControl.tsx (Status: Partial Implementation)**
- **Current:** Microphone capture using `navigator.mediaDevices.getUserMedia()`
- **Current:** AudioContext creation and cleanup
- **Current:** Mute button (UI only, no actual audio control)
- **Missing:** ASR (Speech-to-Text)
- **Missing:** TTS (Text-to-Speech)
- **Missing:** Integration with conversation engine
- **Missing:** Continuous conversation flow
- **Missing:** Interruption capability

**UniverseCanvas.tsx (Status: Complete but Not Mounted)**
- **Current:** Canvas 2D implementation
- **Current:** Pulsing radial sphere with gradient
- **Current:** Single orbit ring with rotation
- **Current:** Responsive sizing
- **Current:** Animation loop with cleanup
- **Missing:** Integration into application
- **Missing:** State-driven animation (LISTENING, THINKING, SPEAKING)
- **Missing:** Audio reactivity
- **Missing:** Multiple orbital layers
- **Missing:** Particle effects

**ChatInterface.tsx (Status: Complete)**
- **Current:** Full chat interface with message history
- **Current:** Guest and authenticated modes
- **Current:** VoiceControl imported but only basic UI
- **Current:** Integration with backend AI service
- **Missing:** Live Voice button
- **Missing:** Voice session state management
- **Missing:** Universe Orb integration
- **Missing:** ASR/TTS integration

**Model Registry (model_registry.py) (Status: Complete)**
- **Registered Models:**
  - nexus-core-01 (candidate_primary)
  - nexus-medium (fallback)
  - nexus-core-02 (specialist_reasoning)
  - nexus-core-03 (specialist_math)
  - nexus-core-04 (specialist_knowledge)
- **Status:** All models have SHA-256 verification
- **Status:** Local checkpoint loading only
- **Missing:** API endpoint to expose model status to frontend

### 1.3 ASR/TTS Capability Check

**ASR (Speech-to-Text):**
- **Search Results:** No ASR implementation found in Python or TypeScript
- **Status:** NOT IMPLEMENTED
- **Recommendation:** Build audio capture foundation, document missing ASR capability

**TTS (Text-to-Speech):**
- **Search Results:** No TTS implementation found
- **Status:** NOT IMPLEMENTED
- **Recommendation:** Build audio playback foundation, document missing TTS capability

### 1.4 Hardware Constraints

**Previously Reported:**
- Intel i3-4130 (2 cores, 4 threads, 3.4 GHz)
- 8GB RAM
- Intel HD Graphics 4400 (no CUDA)
- ~1.6GB free C: drive space

**Implications:**
- No GPU acceleration for WebGL
- Limited RAM for heavy animations
- Cannot download large models
- Must optimize for CPU-only rendering

---

## 2. Implementation Plan

### 2.1 Phase A: Live Voice Foundation

**Objective:** Add Live Voice button and state management to ChatInterface

**Components to Create:**
1. `LiveVoiceButton.tsx` - Dedicated Live Voice button component
2. `VoiceSessionManager.tsx` - Voice session state management
3. `VoiceSessionOverlay.tsx` - Overlay for active voice session with Universe Orb

**Components to Modify:**
1. `ChatInterface.tsx` - Add Live Voice button, integrate voice session
2. `VoiceControl.tsx` - Enhance with proper state management

**Backend Requirements:**
- None (audio capture is browser-side)

**Database Changes:**
- None (voice sessions can be ephemeral)

**Security Considerations:**
- Microphone permission handling
- Permission denial error recovery
- Cleanup on session end

**Potential Regressions:**
- None (new feature addition)

---

### 2.2 Phase B: Enhanced Universe Orb

**Objective:** Enhance UniverseCanvas and integrate with voice states

**Components to Modify:**
1. `UniverseCanvas.tsx` - Add state-driven animation, multiple orbital layers, particle effects

**Components to Create:**
1. `UniverseOrb.tsx` - Wrapper component that manages UniverseCanvas with voice state

**Animation States to Implement:**
- IDLE - Calm cosmic appearance, slow orbital movement
- LISTENING - Active visual, sound-wave reactions
- THINKING - Dynamic orbital motion, increased light activity
- SPEAKING - Pulse according to audio amplitude, ring reactivity
- INTERRUPTED - Smooth transition back to LISTENING
- SESSION_ENDED - Return to IDLE

**Technical Approach:**
- Canvas 2D (no WebGL required for basic effects)
- Audio reactivity using Web Audio API analyzer
- Multiple orbital rings with different speeds
- Particle system for depth effect
- Reduced-motion preference support

**Performance Optimizations:**
- Stop animation when not in voice session
- Use requestAnimationFrame with proper cleanup
- Limit particle count for low-end hardware
- CSS fallback for browsers without Canvas support

---

### 2.3 Phase C: Developer Workspace Navigation

**Objective:** Add Developer section to navigation

**Components to Modify:**
1. `Sidebar.tsx` - Add "Developer" navigation item
2. `MainContent.tsx` - Add route handling for "developer"

**Components to Create:**
1. `DeveloperWorkspace.tsx` - Main Developer page component
2. `DeveloperNavigation.tsx` - Internal navigation for Developer sections

**Navigation Structure:**
- Overview
- My Models
- Model Playground
- API Platform (Coming Soon)
- API Keys (Coming Soon)
- Documentation (Coming Soon)
- Usage & Analytics (Coming Soon)
- Developer Settings (Coming Soon)

**Database Changes:**
- None (read-only model registry)

**Security Considerations:**
- Developer section should be accessible to authenticated users only
- No sensitive information exposed

---

### 2.4 Phase D: Developer Overview Dashboard

**Objective:** Create overview dashboard with real model information

**Components to Create:**
1. `DeveloperOverview.tsx` - Overview dashboard component

**Backend Requirements:**
- New API endpoint: `GET /api/v1/developer/models/status`
- Endpoint should query model registry and return real model information

**Data to Display:**
- NexusAI Developer Platform status (in development)
- Available internal models (from model registry)
- Model loading status
- Model availability
- Model version
- Model architecture information
- Inference service status

**Data Source:**
- Model registry (model_registry.py)
- ML service health endpoint

**No Fabrication Policy:**
- Do not show model performance metrics without real data
- Do not show API request counts without real data
- Do not show latency without real data
- Show unavailable information as "Not Available"

---

### 2.5 Phase E: My Models Section

**Objective:** Display NexusAI's own model inventory

**Components to Create:**
1. `MyModels.tsx` - Model inventory component

**Backend Requirements:**
- Reuse `/api/v1/developer/models/status` endpoint
- Model data comes from model registry

**Models to Display:**
- NexusAI Core-01
- NexusAI Core-02
- NexusAI Core-03
- NexusAI Core-04
- NexusAI Medium (fallback)

**Model Information per Model:**
- Model name
- Model ID
- Architecture
- Version
- Parameter count
- Checkpoint status
- Model loading status
- Model specialization
- Tokenizer
- Context configuration
- Supported language
- Inference availability

**Status Labels:**
- Registered
- Available
- Loaded
- Unloaded
- Failed
- Experimental
- Planned

**Safety:**
- Do not allow users to change model routing without backend implementation
- Do not allow checkpoint overwriting without backend implementation
- Read-only display only

---

### 2.6 Phase F: Model Playground Foundation

**Objective:** Create foundation for model testing

**Components to Create:**
1. `ModelPlayground.tsx` - Playground component

**Backend Requirements:**
- Existing `/api/v1/ai/chat` endpoint can be reused
- No new endpoints required initially

**Features:**
- Model selection dropdown (if backend supports)
- Test prompt input
- Submit button
- Response display
- Response metadata display
- Error display

**Limitations:**
- If model selection is not supported by backend, show as unavailable
- Do not create fake controls
- All inference must use NexusAI's own model services

**No External AI:**
- Do not use third-party AI providers
- Do not expose internal secrets
- Do not expose private checkpoint paths

---

### 2.7 Phase G: API Platform Architecture Design

**Objective:** Design extensible architecture for future public API

**Design Document:**
1. `API_PLATFORM_ARCHITECTURE.md` - Architecture design document

**Architecture Components:**
- Developer accounts (future)
- API key generation (future)
- API key revocation (future)
- API authentication (future)
- API usage tracking (future)
- Rate limiting (future)
- Request validation (future)
- Model selection (future)
- Usage quotas (future)
- Error handling (future)
- API versioning (future)
- Developer documentation (future)
- Usage analytics (future)
- Billing integration (future)

**Proposed Endpoints (Future):**
- `POST /v1/chat/completions`
- `GET /v1/models`
- `GET /v1/usage`
- `POST /v1/chat`

**Documentation Structure:**
- Authentication
- Request format
- Response format
- Error codes
- Model identifiers
- Rate limits
- Versioning
- Example requests

**Security Design:**
- Cryptographically secure key generation
- Secure hash storage where practical
- Display full key only once at creation
- Revocation support
- Account association
- Authorization enforcement
- Rate limits
- Cross-account access prevention
- No key exposure in logs
- No localStorage storage of keys
- No internal service credential exposure

**Implementation Phases:**
- Phase A - Developer UI Foundation
- Phase B - Internal API Foundation
- Phase C - Developer Authentication and API Keys
- Phase D - Public Developer API

**Current Scope:**
- Phase A only (UI Foundation)
- No public API exposure
- No API key generation
- No public endpoints

---

## 3. ASR/TTS Reality Check

### 3.1 Current Status

**ASR (Speech-to-Text):**
- **Status:** NOT IMPLEMENTED
- **No local speech recognition model found**
- **No Whisper implementation found**
- **No browser SpeechRecognition integration found**

**TTS (Text-to-Speech):**
- **Status:** NOT IMPLEMENTED
- **No local TTS engine found**
- **No Web Speech API synthesis found**
- **No external TTS service integration found**

### 3.2 Implementation Strategy

**Phase 1: Audio Capture Foundation (Current Task)**
- Implement microphone capture with proper permission handling
- Implement audio buffering
- Implement audio visualization
- Integrate with conversation engine (text input)
- **Result:** User can speak, but no speech recognition
- **User Experience:** Microphone button works, audio is captured, but must type or use text input

**Phase 2: ASR Integration (Future Task, Not in Scope)**
- Research local ASR options (Whisper, Vosk, etc.)
- Evaluate hardware requirements
- Implement NexusAI's own ASR or integrate local model
- **Hardware Requirement:** May need GPU for real-time ASR
- **Blocker:** Current hardware (Intel i3, 8GB RAM, no GPU) is insufficient

**Phase 3: TTS Integration (Future Task, Not in Scope)**
- Research local TTS options
- Implement NexusAI's own TTS or integrate local model
- Support Bengali and English
- **Hardware Requirement:** May need GPU for real-time TTS
- **Blocker:** Current hardware (Intel i3, 8GB RAM, no GPU) is insufficient

### 3.3 Honest Reporting

**What Will Work:**
- Microphone capture
- Audio visualization
- Permission handling
- Session state management
- Integration with text-based chat
- Universe Orb animations

**What Will NOT Work:**
- Automatic speech recognition
- Automatic voice generation
- Continuous voice-to-voice conversation
- Speech input without typing

**Documentation Requirement:**
- Clearly label Live Voice as "Microphone Capture + Text Chat"
- Do not claim ASR/TTS capabilities
- Do not substitute external AI services
- Document hardware requirements for future ASR/TTS

---

## 4. Testing Plan

### 4.1 Existing Application Regression Tests

**Manual Testing Required:**
- Homepage loads
- Login works
- Logout works
- Sidebar navigation works
- Chat works
- New Chat creates genuinely new conversation
- Existing conversations remain isolated
- History works
- Pinned items work
- Settings works
- Profile menu works
- Desktop layout works
- Mobile layout works

### 4.2 Live Voice Tests

**Microphone Capture Tests:**
- Live Voice button is visible
- Clicking it requests microphone permission
- Denied permission produces useful error
- Granted permission starts actual audio capture
- Microphone stream is released on session end
- AudioContext is properly cleaned up

**State Management Tests:**
- Correct animation state shown for each phase
- State transitions are predictable
- IDLE → REQUESTING_PERMISSION → LISTENING → SESSION_ENDED
- Error state handles failures gracefully

**Universe Orb Tests:**
- Orb renders correctly
- Animation is smooth
- State changes are correct
- Animation stops appropriately
- No excessive CPU or memory use
- Reduced-motion behavior works
- Mobile rendering works

### 4.3 Developer Workspace Tests

**Navigation Tests:**
- Developer navigation works
- Pages render correctly
- Unauthorized access is blocked (if implemented)
- User data remains isolated

**Model Inventory Tests:**
- Model inventory matches real registry
- Status values come from actual backend data
- No internal secrets are exposed
- Non-implemented features are clearly marked

### 4.4 Browser Verification

**Required:**
- Playwright or manual browser testing
- Desktop and mobile screenshots
- Console error logs
- Network request logs

---

## 5. Security Considerations

### 5.1 Microphone Privacy

- Only request microphone with explicit user action
- Show clear permission request UI
- Handle permission denial gracefully
- Release microphone stream immediately on session end
- Never store or transmit audio without explicit purpose

### 5.2 Developer Access Control

- Developer section accessible to authenticated users only
- No sensitive model details exposed (checkpoint paths, internal infrastructure)
- No API keys exposed (not implemented, but design prevents exposure)
- No cross-account data leakage

### 5.3 API Platform Security (Future)

- Cryptographically secure key generation
- Secure hash storage
- One-time key display
- Revocation support
- Rate limiting
- Authorization enforcement
- No key exposure in logs
- No localStorage storage

---

## 6. Database Impact

**No Database Changes Required for Current Scope**

**Future Database Changes (Not in Current Scope):**
- Developer accounts table
- API keys table
- Usage tracking table
- API usage logs

---

## 7. Performance Considerations

### 7.1 Animation Performance

- Use Canvas 2D (no WebGL overhead)
- Limit particle count
- Stop animation when not in voice session
- Use requestAnimationFrame with proper cleanup
- Support reduced-motion preference

### 7.2 Audio Performance

- Limit audio buffer size
- Clean up AudioContext on session end
- Release MediaStream tracks immediately
- Use efficient audio visualization

### 7.3 Hardware Constraints

- Optimize for Intel i3, 8GB RAM
- No GPU required for basic Canvas 2D
- No large memory allocations
- Battery-efficient animations

---

## 8. Implementation Sequence

**Priority Order:**

1. **Phase A: Live Voice Foundation**
   - Create LiveVoiceButton.tsx
   - Create VoiceSessionManager.tsx
   - Modify ChatInterface.tsx
   - Test microphone capture

2. **Phase B: Enhanced Universe Orb**
   - Modify UniverseCanvas.tsx
   - Create UniverseOrb.tsx
   - Integrate with voice states
   - Test animations

3. **Phase C: Developer Navigation**
   - Modify Sidebar.tsx
   - Modify MainContent.tsx
   - Create DeveloperWorkspace.tsx
   - Test navigation

4. **Phase D: Developer Overview**
   - Create DeveloperOverview.tsx
   - Create API endpoint `/api/v1/developer/models/status`
   - Test real model data

5. **Phase E: My Models**
   - Create MyModels.tsx
   - Display model inventory
   - Test data accuracy

6. **Phase F: Model Playground**
   - Create ModelPlayground.tsx
   - Test with existing chat endpoint
   - Document limitations

7. **Phase G: API Platform Architecture**
   - Create architecture design document
   - No implementation (design only)

8. **Testing & Verification**
   - Regression tests
   - Live Voice tests
   - Universe Orb tests
   - Developer Workspace tests
   - Browser verification

9. **Documentation**
   - Implementation report
   - ASR/TTS status documentation
   - Future roadmap

---

## 9. Known Limitations

### 9.1 ASR/TTS

**Current Hardware Constraints:**
- Intel i3-4130 (2 cores, 4 threads, 3.4 GHz)
- 8GB RAM
- Intel HD Graphics 4400 (no CUDA)
- ~1.6GB free C: drive space

**Implications:**
- Cannot run real-time ASR on this hardware
- Cannot run real-time TTS on this hardware
- Cannot download large models
- Must use text-based interaction

**Honest Labeling:**
- Live Voice = Microphone Capture + Text Chat
- NOT "Voice Conversation"
- NOT "Speech Recognition"
- NOT "Voice Generation"

### 9.2 API Platform

**Current Status:**
- Design phase only
- No public API
- No API keys
- No rate limiting
- No billing

**Future Requirements:**
- Production deployment
- Authentication service
- Rate limiting infrastructure
- Monitoring and logging
- Security testing

---

## 10. Risk Assessment

**Critical Risks:** None

**High Risks:** None

**Medium Risks:**
- Microphone permission denial handling (user education)
- Animation performance on low-end hardware (optimization)

**Low Risks:**
- User confusion about ASR/TTS limitations (clear documentation)
- Developer section complexity (simple UI initially)

---

## 11. Success Criteria

**Phase A (Live Voice Foundation):**
- [ ] Live Voice button visible in ChatInterface
- [ ] Microphone permission request works
- [ ] Audio capture works
- [ ] State management works
- [ ] Cleanup works

**Phase B (Universe Orb):**
- [ ] Universe Orb renders
- [ ] Animation responds to states
- [ ] Animation stops appropriately
- [ ] Performance acceptable

**Phase C (Developer Navigation):**
- [ ] Developer navigation item added
- [ ] Developer Workspace accessible
- [ ] Navigation works

**Phase D (Developer Overview):**
- [ ] Overview dashboard displays
- [ ] Model information from real registry
- [ ] No fabricated data

**Phase E (My Models):**
- [ ] Model inventory displays
- [ ] Model data matches registry
- [ ] Status labels accurate

**Phase F (Model Playground):**
- [ ] Playground displays
- [ ] Test prompt works
- [ ] Response displays
- [ ] No external AI used

**Phase G (API Platform):**
- [ ] Architecture document created
- [ ] Security design documented
- [ ] Implementation phases defined

**Testing:**
- [ ] Existing application regression tests pass
- [ ] Live Voice tests pass
- [ ] Universe Orb tests pass
- [ ] Developer Workspace tests pass
- [ ] Browser verification complete

**Documentation:**
- [ ] Implementation report created
- [ ] ASR/TTS status documented
- [ ] Future roadmap documented

---

## 12. Approval Required

**Before Implementation:**
- [ ] User reviews this implementation plan
- [ ] User approves implementation scope
- [ ] User acknowledges ASR/TTS limitations
- [ ] User approves no external AI dependency policy

**Before Any Database Changes:**
- [ ] Explicit user approval for schema changes
- [ ] Explicit user approval for migrations

**Before Any GitHub Changes:**
- [ ] Explicit user approval for README.md publication
- [ ] No other GitHub operations authorized

---

**Plan Status: READY FOR USER REVIEW**
