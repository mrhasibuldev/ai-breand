# NexusAI Live Voice Testing and Acceptance Plan

**Date:** 2026-11-20
**Plan Type:** Testing and Acceptance Criteria
**Status:** PROPOSED (READ-ONLY Planning Document)

---

## Executive Summary

This plan defines comprehensive testing strategies and acceptance criteria for the Live Voice system to ensure quality, performance, and reliability.

---

## Testing Strategy

### Unit Testing

**Scope:** Individual components

**Components to Test:**

- Audio capture module
- VAD module
- Audio segmentation
- ASR inference
- TTS inference
- Voice session manager
- Animation controller

**Tools:** Pytest (Python), Jest (TypeScript)

**Coverage Target:** 80%+

---

## Integration Testing

**Scope:** Component interactions

**Test Scenarios:**

1. Audio capture → VAD → Segmentation
2. ASR → Language detection → Intent classification
3. Core routing → Text generation
4. Text generation → TTS → Audio streaming
5. Voice session lifecycle
6. Interruption handling
7. Homepage ↔ Chat integration

**Tools:** Playwright (E2E), Custom test harness

---

## End-to-End Testing

**Scope:** Complete user workflows

**Test Scenarios:**

### Scenario 1: Homepage Voice Entry

1. User opens Homepage
2. User clicks voice button
3. User grants microphone permission
4. User speaks in Bengali
5. AI responds in Bengali
6. Verify response correctness
7. Verify conversation saved

### Scenario 2: Chat Voice Mode

1. User opens Chat
2. User clicks microphone button
3. User speaks in English
4. AI responds in English
5. User switches to text input
6. User types message
7. AI responds
8. Verify hybrid mode works

### Scenario 3: Conversation Interruption

1. User starts voice conversation
2. AI begins speaking
3. User interrupts
4. AI stops immediately
5. User speaks new message
6. AI responds to new message
7. Verify context preserved

### Scenario 4: Multilingual Conversation

1. User speaks in Bengali
2. AI responds in Bengali
3. User speaks in English
4. AI responds in English
5. User speaks in Banglish
6. AI responds in Banglish
7. Verify language detection

### Scenario 5: Voice Session Cleanup

1. User starts voice session
2. User ends session
3. Verify microphone released
4. Verify audio buffers cleared
5. Verify no background recording

**Tools:** Playwright, Manual testing

---

## Performance Testing

### Latency Testing

**Metrics:**

- Time to first transcription
- Time to first AI response
- Time to first generated audio
- Interruption detection latency
- Audio interruption latency

**Targets (Initial):**

- Time to first transcription: < 500ms
- Time to first AI response: < 2s
- Time to first generated audio: < 3s
- Interruption detection: < 100ms
- Audio interruption: < 50ms

**Targets (2050 Vision):**

- Time to first transcription: < 200ms
- Time to first AI response: < 500ms
- Time to first generated audio: < 700ms
- Interruption detection: < 50ms
- Audio interruption: < 20ms

**Tools:** Custom latency measurement, Browser DevTools

### Quality Testing

**ASR Quality:**

- Bengali WER: < 30% (initial), < 10% (vision)
- English WER: < 20% (initial), < 5% (vision)
- Banglish WER: < 35% (initial), < 15% (vision)

**TTS Quality:**

- MOS (Mean Opinion Score): 3.5/5 (initial), 4.5/5 (vision)
- Intelligibility: Acceptable (initial), High (vision)
- Naturalness: Basic (initial), Near-human (vision)

**Tools:** WER calculation scripts, MOS testing (human evaluation)

### Resource Testing

**CPU Usage:**

- Idle: < 10%
- Listening: < 20%
- Processing: < 50%
- Speaking: < 30%

**Memory Usage:**

- Idle: < 200MB
- Active: < 500MB
- Peak: < 1GB

**Frame Rate:**

- Desktop: 60 FPS (medium/high quality)
- Mobile: 30 FPS (low quality)
- Low-end: 24 FPS (Canvas fallback)

**Tools:** Browser DevTools Performance tab, CPU profiling

---

## Security Testing

### Privacy Testing

**Test Scenarios:**

1. Verify microphone permission only on user action
2. Verify recording indicator visible when active
3. Verify no background recording when session inactive
4. Verify audio not stored without user consent
5. Verify user can delete stored audio
6. Verify retention policy enforced

**Tools:** Manual testing, Privacy audit

### Security Testing

**Test Scenarios:**

1. Verify HTTPS for all audio transmission
2. Verify session isolation between users
3. Verify conversation isolation
4. Verify no cross-account data access
5. Verify audio encryption at rest (if stored)
6. Verify audit logging

**Tools:** Network analysis, Security audit

---

## Accessibility Testing

**WCAG 2.1 AA Compliance:**

**Test Scenarios:**

1. Screen reader announces voice state
2. Keyboard navigation to voice controls
3. Voice-only alternative to voice input
4. Visual indicators for audio events
5. Caption support for AI speech (future)

**Tools:** Screen reader testing (NVDA, JAWS), Keyboard-only testing

---

## Browser Compatibility Testing

**Browsers:**

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

**Platforms:**

- Windows 10/11
- macOS 11+
- Linux (Ubuntu 20.04+)
- Android 10+
- iOS 14+

**Test Scenarios:**

1. Audio capture works on all browsers
2. WebGL fallback to Canvas 2D where needed
3. Audio streaming works on all browsers
4. Microphone permission works correctly

**Tools:** BrowserStack, Manual testing

---

## Load Testing

**Concurrent Users:**

- 10 concurrent voice sessions
- 50 concurrent voice sessions
- 100 concurrent voice sessions

**Metrics:**

- Server response time
- Error rate
- CPU/memory usage
- Audio quality degradation

**Tools:** Locust, JMeter

---

## Acceptance Criteria

### Must-Have (P0)

1. **Functional:**
   - [ ] User can start voice session from Homepage
   - [ ] User can start voice session from Chat
   - [ ] ASR transcribes Bengali speech
   - [ ] ASR transcribes English speech
   - [ ] TTS generates Bengali speech
   - [ ] TTS generates English speech
   - [ ] User can interrupt AI speech
   - [ ] Context preserved after interruption
   - [ ] Hybrid mode (voice + text) works
   - [ ] Voice session ends cleanly

2. **Performance:**
   - [ ] Time to first transcription < 500ms
   - [ ] Time to first AI response < 2s
   - [ ] Time to first generated audio < 3s
   - [ ] Interruption detection < 100ms
   - [ ] Audio interruption < 50ms

3. **Quality:**
   - [ ] Bengali WER < 30%
   - [ ] English WER < 20%
   - [ ] Voice intelligibility: Acceptable

4. **Privacy:**
   - [ ] Microphone permission explicit
   - [ ] Recording indicator visible
   - [ ] No background recording
   - [ ] No permanent storage by default
   - [ ] User can delete audio

5. **Security:**
   - [ ] HTTPS for all transmission
   - [ ] Session isolation verified
   - [ ] Conversation isolation verified

### Should-Have (P1)

1. **Functional:**
   - [ ] Banglish ASR support
   - [ ] Banglish TTS support
   - [ ] Voice personalization settings
   - [ ] Adaptive quality levels
   - [ ] Visual 2050 Universe complete

2. **Performance:**
   - [ ] CPU inference < 1s
   - [ ] Memory usage < 1GB
   - [ ] 60 FPS on medium-end devices

3. **Quality:**
   - [ ] MOS > 3.5
   - [ ] Frame rate stable

### Nice-to-Have (P2)

1. **Functional:**
   - [ ] Real-time streaming transcription
   - [ ] Voice commands
   - [ ] Multi-user voice chat
   - [ ] Voice emotion detection

2. **Performance:**
   - [ ] GPU inference < 500ms
   - [ ] Frame rate > 60 FPS
   - [ ] Adaptive bitrate

3. **Quality:**
   - [ ] MOS > 4.0
   - [ ] Naturalness: Near-human

---

## Test Automation

### Automated Tests

**Unit Tests:**

- Audio processing functions
- VAD logic
- ASR/TTS inference (mocked)
- Session state machine

**Integration Tests:**

- API endpoints
- Model routing
- Database operations

**E2E Tests:**

- Basic voice flow
- Homepage entry
- Chat integration
- Session cleanup

**Tools:** Pytest, Jest, Playwright

### Manual Tests

**Required Manual Testing:**

- Voice quality assessment
- Audio intelligibility
- Naturalness evaluation
- UX assessment
- Browser compatibility (full matrix)
- Accessibility (screen reader)

---

## Bug Reporting

**Severity Levels:**

**P0 (Critical):**

- Voice doesn't work at all
- Microphone permission fails
- Server crashes
- Security vulnerability
- Privacy violation

**P1 (High):**

- Poor ASR accuracy (< 50% WER)
- Poor TTS quality (unintelligible)
- Performance severely degraded
- Browser incompatibility (major browsers)

**P2 (Medium):**

- Minor performance issues
- Visual glitches
- Minor browser incompatility
- UI issues

**P3 (Low):**

- Cosmetic issues
- Nice-to-have features

---

## Classification

| Test Category         | Classification |
| --------------------- | -------------- |
| Unit Testing          | PROPOSED       |
| Integration Testing   | PROPOSED       |
| E2E Testing           | PROPOSED       |
| Performance Testing   | PROPOSED       |
| Quality Testing       | PROPOSED       |
| Security Testing      | PROPOSED       |
| Privacy Testing       | PROPOSED       |
| Accessibility Testing | PROPOSED       |
| Browser Compatibility | PROPOSED       |
| Load Testing          | PROPOSED       |
| Acceptance Criteria   | PROPOSED       |

---

**Testing and Acceptance Plan Completed:** 2026-11-20
**Next Phase:** Final Forensic Report
