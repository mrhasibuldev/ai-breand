# NexusAI Live Voice Master Architecture

**Date:** 2026-11-20
**Architecture Type:** Independent Speech-to-Speech System
**Status:** PROPOSED (READ-ONLY Planning Document)

---

## Executive Summary

NexusAI Live Voice is an independent real-time speech-to-speech conversation system that uses NexusAI's own speech recognition, language understanding, and voice generation models. This architecture is designed to enable natural voice conversations without external AI services.

**Core Principle:** Complete independence - no OpenAI, Google, ElevenLabs, or external speech APIs.

**Current State:** None of the required components exist. This is a greenfield architecture design.

---

## Complete Speech-to-Speech Pipeline

```
User Speech
    ↓
[1] Audio Capture (Browser MediaDevices API)
    ↓
[2] Audio Preprocessing (Noise suppression, normalization)
    ↓
[3] Voice Activity Detection (Start/stop detection)
    ↓
[4] Audio Segmentation (Chunking for streaming)
    ↓
[5] NexusAI Speech Recognition (ASR Model)
    ↓
[6] Text Transcript (Bengali/English/Banglish)
    ↓
[7] Language Detection (Existing)
    ↓
[8] Intent Classification (Existing)
    ↓
[9] Core Routing (Core 1/2/3/4)
    ↓
[10] Text Response Generation
    ↓
[11] NexusAI Voice Generation (TTS Model)
    ↓
[12] Audio Streaming (Web Audio API)
    ↓
User Hears Response
```

---

## Component 1: Audio Capture

### Technology: Browser MediaDevices API

**Browser APIs:**

- `navigator.mediaDevices.getUserMedia({ audio: true })`
- MediaStream for raw audio input
- AudioContext for processing

**Implementation:**

```typescript
// apps/web/lib/audio-capture.ts
class AudioCapture {
  private stream: MediaStream | null = null;
  private audioContext: AudioContext | null = null;
  private source: MediaStreamAudioSourceNode | null = null;

  async startCapture(): Promise<void> {
    this.stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    this.audioContext = new AudioContext({ sampleRate: 16000 });
    this.source = this.audioContext.createMediaStreamSource(this.stream);
  }

  stopCapture(): void {
    if (this.stream) {
      this.stream.getTracks().forEach((track) => track.stop());
    }
    if (this.audioContext) {
      await this.audioContext.close();
    }
  }
}
```

**Sample Rate:** 16 kHz (balance between quality and bandwidth)
**Format:** PCM 16-bit mono
**Permissions:** Explicit user permission required

---

## Component 2: Audio Preprocessing

### Noise Suppression

**Approach:** Browser-native WebRTC noise suppression where available

**Implementation:**

```typescript
const audioTrack = stream.getAudioTracks()[0];
const constraints = {
  echoCancellation: true,
  noiseSuppression: true,
  autoGainControl: true,
};
await audioTrack.applyConstraints(constraints);
```

**Fallback:** If browser doesn't support, minimal preprocessing in Python

### Audio Normalization

**Operations:**

- Gain normalization (RMS target -20 dB)
- DC offset removal
- Clipping prevention

**Implementation:** Python (Numpy/SciPy)

---

## Component 3: Voice Activity Detection (VAD)

### Purpose

Detect when user starts and stops speaking to enable:

- Automatic speech start detection
- Conversation turn-taking
- Interruption detection
- Energy-efficient processing (only process speech segments)

### Technology: WebRTC VAD or Custom Energy-Based VAD

**Option 1: WebRTC VAD (Browser-native)**

- Use WebRTC Voice Activity Detection
- Already available in MediaStream
- Minimal implementation effort

**Option 2: Custom Energy-Based VAD (Python)**

- Simple energy threshold
- More control
- Better for offline processing

**Proposed:** Start with WebRTC VAD, custom Python VAD fallback

### VAD Logic

```python
# packages/ai-core/audio/vad.py
class VoiceActivityDetector:
    def __init__(self, sample_rate=16000, frame_duration_ms=30):
        self.sample_rate = sample_rate
        self.frame_size = int(sample_rate * frame_duration_ms / 1000)
        self.energy_threshold = 0.01  # Configurable
        self.speech_frames = 0
        self.silence_frames = 0
        self.speech_threshold = 10  # Frames to consider speech started
        self.silence_threshold = 20  # Frames to consider speech ended

    def is_speech(self, audio_frame):
        energy = np.sqrt(np.mean(audio_frame ** 2))
        if energy > self.energy_threshold:
            self.speech_frames += 1
            self.silence_frames = 0
            return self.speech_frames >= self.speech_threshold
        else:
            self.silence_frames += 1
            if self.silence_frames >= self.silence_threshold:
                self.speech_frames = 0
            return False
```

---

## Component 4: Audio Segmentation

### Purpose

Chunk audio for streaming ASR to enable:

- Low-latency transcription
- Real-time feedback
- Memory-efficient processing

### Segmentation Strategy

**Frame-based Segmentation:**

- Frame size: 30ms (480 samples at 16 kHz)
- Overlap: 10ms (for continuity)
- Buffer: 500ms (for context)

**Streaming Approach:**

1. Capture audio frames
2. Accumulate in buffer
3. When VAD detects speech start, start streaming to ASR
4. When VAD detects speech end, flush remaining buffer
5. Combine partial transcriptions

---

## Component 5: NexusAI Speech Recognition (ASR)

### Architecture: Independent ASR Model

**Model Type:** End-to-end Speech Recognition
**Architecture Options:**

1. CTC-based (Connectionist Temporal Classification)
2. Attention-based Encoder-Decoder
3. Transformer-based (Conformer)

**Proposed:** CTC-based for initial implementation (simpler, faster)
**Future:** Transformer-based for better accuracy

### Input

- Audio: 16 kHz PCM mono
- Features: Mel-frequency cepstral coefficients (MFCCs) or Mel-spectrograms
- Frame size: 25ms
- Hop size: 10ms
- Features per frame: 40 (MFCCs) or 80 (Mel-spectrograms)

### Output

- Text transcript
- Language detection (Bengali/English/Mixed)
- Confidence scores
- Timestamps (for alignment)

### Model Configuration (Target)

```
Architecture: CTC-based (initial)
Input: Mel-spectrogram (80 features)
Encoder: 6-layer CNN + 3-layer LSTM
Decoder: CTC decoder
Vocabulary: Bengali + English characters + punctuation
Parameters: ~50M (target)
Context: 300ms context window
```

### Implementation Location

```
packages/ai-core/audio/asr/
├── __init__.py
├── model.py          # ASR model architecture
├── feature_extractor.py  # MFCC/Mel extraction
├── decoder.py        # CTC decoder
├── inference.py      # ASR inference engine
└── training.py       # ASR training script
```

### Integration with ML Service

**New Endpoint:** `/asr/transcribe`
**Request:**

```json
{
  "audio_data": "base64_encoded_pcm",
  "sample_rate": 16000,
  "language_hint": "auto"
}
```

**Response:**

```json
{
  "transcript": "Hello NexusAI",
  "language": "english",
  "confidence": 0.95,
  "segments": [...]
}
```

---

## Component 6: Text Transcript Processing

### Language Detection

**Existing:** Reuse existing language detection
**File:** `packages/ai-core/ml-service/model_router.py`
**Function:** `detect_language_v2()`

### Intent Classification

**Existing:** Reuse existing intent classification
**File:** `packages/ai-core/ml-service/model_router.py`
**Function:** `classify_intent_v2()`

### Integration Point

```
ASR Transcript
    ↓
Language Detection (existing)
    ↓
Intent Classification (existing)
    ↓
Core Routing (existing)
    ↓
Text Response Generation (existing)
```

---

## Component 7: Text Response Generation

### Existing Components

**Reuse:** Core 1/2/3/4 routing and generation
**File:** `packages/ai-core/ml-service/model_router.py`
**Class:** `NexusBrain`

### Pipeline

1. Receive transcript from ASR
2. Detect language
3. Classify intent
4. Route to appropriate Core
5. Generate text response
6. Return to TTS

### Modifications Required

**New Request Type:** Voice-mode request
**Endpoint:** `/orchestrate` (extend existing)
**Add Parameter:** `mode: "text" | "voice"`
**Add Response Field:** `response_text` (for TTS input)

---

## Component 8: NexusAI Voice Generation (TTS)

### Architecture: Independent TTS Model

**Model Type:** Neural Text-to-Speech
**Architecture Options:**

1. Tacotron 2 (Attention-based encoder-decoder)
2. FastSpeech (Non-autoregressive, faster)
3. VITS (End-to-end variational inference)

**Proposed:** Tacotron 2 for initial implementation (proven, good quality)
**Future:** VITS for better quality and speed

### Input

- Text response from Core
- Language tag (Bengali/English)
- Voice characteristics (future personalization)

### Output

- Audio waveform
- Sample rate: 16 kHz (for bandwidth efficiency)
- Format: PCM 16-bit mono
- Duration: Depends on text length

### Model Configuration (Target)

```
Architecture: Tacotron 2
Encoder: Character embeddings + CNN + LSTM
Decoder: Attention-based LSTM
Vocoder: Griffin-Lim (initial) or Neural vocoder (future)
Vocabulary: Bengali + English characters
Parameters: ~30M (encoder) + ~20M (vocoder)
Sample Rate: 16 kHz
```

### Implementation Location

```
packages/ai-core/audio/tts/
├── __init__.py
├── model.py          # TTS model architecture
├── vocoder.py        # Griffin-Lim or neural vocoder
├── synthesis.py      # Text-to-audio synthesis
├── inference.py      # TTS inference engine
└── training.py       # TTS training script
```

### Integration with ML Service

**New Endpoint:** `/tts/synthesize`
**Request:**

```json
{
  "text": "Hello, how can I help you?",
  "language": "english",
  "voice_id": "default"
}
```

**Response:**

```json
{
  "audio_data": "base64_encoded_pcm",
  "sample_rate": 16000,
  "duration_ms": 1200
}
```

---

## Component 9: Audio Streaming

### Technology: Web Audio API

**Implementation:**

```typescript
// apps/web/lib/audio-streaming.ts
class AudioStreamer {
  private audioContext: AudioContext;
  private queue: Float32Array[] = [];
  private isPlaying: boolean = false;

  async playAudio(audioData: Float32Array): Promise<void> {
    this.queue.push(audioData);
    if (!this.isPlaying) {
      this.isPlaying = true;
      await this.playQueue();
    }
  }

  stop(): void {
    this.queue = [];
    this.isPlaying = false;
  }

  private async playQueue(): Promise<void> {
    while (this.queue.length > 0 && this.isPlaying) {
      const audioData = this.queue.shift()!;
      const buffer = this.audioContext.createBuffer(1, audioData.length, 16000);
      buffer.getChannelData(0).set(audioData);
      const source = this.audioContext.createBufferSource();
      source.buffer = buffer;
      source.connect(this.audioContext.destination);
      source.start();
      await new Promise((resolve) => {
        source.onended = () => resolve(undefined);
      });
    }
    this.isPlaying = false;
  }
}
```

### Streaming Approach

**Chunked Streaming:**

- Generate audio in chunks (e.g., 200ms)
- Stream chunks as they're generated
- Enable faster perceived response time
- Reduce perceived latency

---

## Component 10: Conversation Interruption

### Purpose

Allow user to interrupt AI speech naturally, like human conversation.

### Implementation

**Interruption Detection:**

1. Monitor VAD during AI speech playback
2. If VAD detects user speech:
   - Stop current audio playback
   - Cancel remaining TTS generation
   - Preserve conversation context
   - Capture new user speech
   - Process new input
   - Generate updated response

**State Machine:**

```
IDLE → LISTENING → PROCESSING → SPEAKING → (interrupt) → LISTENING
```

**Priority:** User speech has higher priority than AI speech

---

## Component 11: Voice Session Management

### Session Architecture

**Single Shared Voice Session Manager:**

- Manages voice state across Homepage and Chat
- Prevents duplicate voice sessions
- Handles resource cleanup
- Manages audio permissions

**Implementation:**

```typescript
// apps/web/lib/voice-session-manager.ts
class VoiceSessionManager {
  private session: VoiceSession | null = null;
  private state: VoiceState = 'IDLE';

  startSession(): VoiceSession {
    if (this.session) {
      throw new Error('Voice session already active');
    }
    this.session = new VoiceSession();
    this.state = 'CONNECTING';
    return this.session;
  }

  endSession(): void {
    if (this.session) {
      this.session.cleanup();
      this.session = null;
    }
    this.state = 'IDLE';
  }

  getState(): VoiceState {
    return this.state;
  }
}
```

### States

- IDLE: No active voice session
- CONNECTING: Establishing audio connection
- LISTENING: Waiting for user speech
- PROCESSING: Processing speech/generating response
- THINKING: Core processing
- SPEAKING: AI generating speech
- INTERRUPTED: User interrupted AI speech
- MUTED: Microphone muted
- PAUSED: Session paused
- ERROR: Error occurred
- DISCONNECTED: Session ended

---

## Component 12: Homepage and Chat Integration

### Homepage Integration

**Entry Point:**

- Voice button on Homepage
- Direct voice mode entry
- Transition to Live Voice experience

**Preserve:**

- Existing text-based Homepage functionality
- Non-intrusive addition

### Chat Integration

**Voice Controls:**

- Microphone toggle
- Speaker toggle
- Pause/Resume
- Interrupt button
- End voice session
- Return to text chat

**Preserve:**

- Existing conversation history
- Message rendering
- Conversation isolation
- Homepage-to-Chat fixes

**Hybrid Mode:**

- Allow voice and text in same conversation
- Voice messages rendered as text transcripts
- Text messages remain text
- Seamless switching between modes

---

## Component 13: Privacy and Security

### Audio Privacy

**Requirements:**

- Explicit microphone permission
- Clear recording indicator
- No hidden recording
- No unauthorized background microphone access
- Configurable audio retention
- User-controlled deletion

**Implementation:**

- Permission request only on user action
- Visual indicator when microphone active
- Audio processing only during active session
- No permanent audio storage by default
- Optional local storage (user-controlled)

### Session Security

**Requirements:**

- Secure session lifecycle
- Account isolation
- Conversation isolation
- No cross-user audio leakage
- Secure transmission between services

**Implementation:**

- Session-scoped audio buffers
- Conversation-scoped transcriptions
- HTTPS for all audio transmission
- No cross-account data access

---

## Performance Targets

### Latency Targets (Initial)

- Time to first transcription: < 500ms
- Time to first AI response: < 2s
- Time to first generated audio: < 3s
- Interruption detection: < 100ms
- Audio interruption: < 50ms

### Latency Targets (2050 Vision)

- Time to first transcription: < 200ms
- Time to first AI response: < 500ms
- Time to first generated audio: < 700ms
- Interruption detection: < 50ms
- Audio interruption: < 20ms

### Quality Targets (Initial)

- Bengali WER: < 30%
- English WER: < 20%
- Voice intelligibility: Acceptable
- Naturalness: Basic

### Quality Targets (2050 Vision)

- Bengali WER: < 10%
- English WER: < 5%
- Voice intelligibility: High
- Naturalness: Near-human

---

## Technology Stack

### Frontend (Browser)

- Audio Capture: MediaDevices API
- Audio Processing: Web Audio API
- Audio Streaming: Web Audio API
- Visuals: WebGL / Three.js
- State Management: React Context

### Backend (Python)

- Audio Processing: NumPy, SciPy
- ASR Model: PyTorch
- TTS Model: PyTorch
- VAD: NumPy / SciPy
- ML Service: FastAPI (existing)

### No External Dependencies

- No OpenAI APIs
- No Google APIs
- No ElevenLabs
- No external speech services
- No cloud AI services

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                     Browser (Web)                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐   │
│  │ Audio       │  │ Voice       │  │ 2050        │   │
│  │ Capture     │  │ Session     │  │ Universe    │   │
│  │ Manager     │  │ Manager     │  │ Renderer    │   │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘   │
│         │                │                │           │
│         └────────────────┴────────────────┘           │
│                    ┌──────────────┐                    │
│                    │ Voice UI     │                    │
│                    └──────┬───────┘                    │
└───────────────────────────┼────────────────────────────┘
                            │ WebSocket / HTTP
┌───────────────────────────┼────────────────────────────┐
│                           ▼                             │
│              ┌────────────────────┐                    │
│              │   API Server        │                    │
│              │   (Fastify)         │                    │
│              └──────────┬─────────┘                    │
│                         │                               │
│                         ▼                               │
│              ┌────────────────────┐                    │
│              │   ML Service        │                    │
│              │   (FastAPI)         │                    │
│              └──────────┬─────────┘                    │
│                         │                               │
│    ┌────────────────────┼────────────────────┐        │
│    │                    │                    │        │
│    ▼                    ▼                    ▼        │
│ ┌─────────┐       ┌─────────┐        ┌─────────┐  │
│ │   ASR   │       │  Core   │        │   TTS   │  │
│ │  Model  │       │ Router  │        │  Model  │  │
│ └─────────┘       └─────────┘        └─────────┘  │
│                         │                               │
│              ┌──────────┴─────────┐                    │
│              │   Core 1/2/3/4     │                    │
│              │   (Text Models)   │                    │
│              └────────────────────┘                    │
└───────────────────────────────────────────────────────┘
```

---

## Classification

| Component                        | Classification              |
| -------------------------------- | --------------------------- |
| Audio Capture (MediaDevices API) | PROPOSED                    |
| Audio Preprocessing              | PROPOSED                    |
| Voice Activity Detection         | PROPOSED                    |
| Audio Segmentation               | PROPOSED                    |
| NexusAI ASR Model                | NOT EXISTENT - Must Develop |
| Language Detection               | VERIFIED (Existing)         |
| Intent Classification            | VERIFIED (Existing)         |
| Core Routing                     | VERIFIED (Existing)         |
| Text Response Generation         | VERIFIED (Existing)         |
| NexusAI TTS Model                | NOT EXISTENT - Must Develop |
| Audio Streaming (Web Audio API)  | PROPOSED                    |
| Conversation Interruption        | PROPOSED                    |
| Voice Session Management         | PROPOSED                    |
| Homepage Integration             | PROPOSED                    |
| Chat Integration                 | PROPOSED                    |
| Privacy and Security             | PROPOSED                    |

---

**Architecture Design Completed:** 2026-11-20
**Next Phase:** Independent Speech Model Strategy
