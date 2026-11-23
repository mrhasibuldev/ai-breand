# NexusAI Independent Speech Model Strategy

**Date:** 2026-11-20
**Strategy Type:** Model Training and Development
**Status:** PROPOSED (READ-ONLY Planning Document)

---

## Executive Summary

NexusAI must develop two independent speech models from scratch:

1. Automatic Speech Recognition (ASR) - Speech-to-Text
2. Text-to-Speech (TTS) - Voice Generation

Both models must be trained on legally usable datasets without external AI dependencies.

---

## ASR Model Strategy

### Target Architecture

**Initial:** CTC-based ASR
**Future:** Transformer-based (Conformer)

### Model Configuration

```
Architecture: CTC-based
Input: Mel-spectrogram (80 features, 25ms windows, 10ms hop)
Encoder: 6-layer CNN + 3-layer LSTM (256 hidden units)
Decoder: CTC decoder
Vocabulary: Bengali characters + English characters + punctuation
Parameters: ~50M
Sample Rate: 16 kHz
Context: 300ms
```

### Dataset Requirements

**Bengali Speech Datasets:**

- OpenSLR Bengali (OpenSLR-47, OpenSLR-52)
- Mozilla Common Voice Bengali
- Bangla ASR dataset (if legally usable)

**English Speech Datasets:**

- Mozilla Common Voice English
- LibriSpeech (for pretraining)
- VoxCeleb (if needed)

**Banglish Data:**

- Synthesize from existing text data using text-to-speech
- Or collect via crowdsourcing

**Total Required:** 500-1000 hours of speech data

### Licensing Investigation

**Must Verify:**

- CC-BY license (commercial use permitted)
- CC0 license (public domain)
- Apache 2.0 license
- Attribution requirements
- Any restrictions on commercial use

**Datasets to Investigate:**

1. Mozilla Common Voice - CC0 (public domain) ✓
2. LibriSpeech - CC-BY (attribution required) ✓
3. OpenSLR - Varied licenses (need verification)
4. Custom collection - Preferred for legal clarity

### Training Pipeline

**Stage 1: Pretraining (English)**

- Dataset: LibriSpeech (100 hours)
- Target: Basic phoneme recognition
- Duration: 1-2 weeks on GPU

**Stage 2: Bengali Fine-tuning**

- Dataset: Bengali speech data (100-200 hours)
- Target: Bengali character recognition
- Duration: 2-3 weeks on GPU

**Stage 3: Mixed Training**

- Dataset: Bengali + English + Banglish
- Target: Multilingual recognition
- Duration: 2-3 weeks on GPU

**Stage 4: Validation and Testing**

- Test on held-out Bengali/English data
- Measure WER (Word Error Rate)
- Optimize hyperparameters

### Hardware Requirements

**Training:**

- GPU: NVIDIA RTX 3080 or better (24GB VRAM)
- RAM: 32GB
- Storage: 200GB (datasets + checkpoints)
- Time: 6-8 weeks total

**Inference:**

- CPU: Modern multi-core CPU (acceptable)
- GPU: Optional but recommended for low latency
- RAM: 8GB minimum
- Latency: 500ms target (CPU), 200ms target (GPU)

---

## TTS Model Strategy

### Target Architecture

**Initial:** Tacotron 2
**Future:** VITS (Variational Inference for Text-to-Speech)

### Model Configuration

```
Architecture: Tacotron 2
Encoder: Character embeddings + CNN + LSTM (256 hidden)
Decoder: Attention-based LSTM (1024 hidden)
Vocoder: Griffin-Lim (initial), Neural vocoder (future)
Vocabulary: Bengali characters + English characters
Parameters: ~30M (encoder) + ~20M (vocoder)
Sample Rate: 16 kHz
```

### Dataset Requirements

**Bengali Text-to-Speech Datasets:**

- LDC Bengali speech corpus (if accessible)
- Custom Bengali recording (preferred)
- Mozilla Common Voice Bengali (if speaker metadata available)

**English Text-to-Speech Datasets:**

- LJSpeech (single speaker, English)
- LibriTTS (multi-speaker, English)
- VCTK (multi-speaker, English)

**Total Required:** 20-50 hours of speech data

### Licensing Investigation

**Must Verify:**

- LDC datasets (commercial license required)
- LJSpeech - CC-BY (attribution required) ✓
- LibriTTS - CC-BY (attribution required) ✓
- VCTK - CC-BY (attribution required) ✓
- Custom recording - Preferred for legal clarity

### Training Pipeline

**Stage 1: English Pretraining**

- Dataset: LJSpeech (single speaker)
- Target: Basic English synthesis
- Duration: 1-2 weeks on GPU

**Stage 2: Bengali Fine-tuning**

- Dataset: Bengali speech data (10-20 hours)
- Target: Bengali synthesis
- Duration: 2-3 weeks on GPU

**Stage 3: Multi-speaker Training (Future)**

- Dataset: Multi-speaker data
- Target: Voice personalization
- Duration: 3-4 weeks on GPU

**Stage 4: Vocoder Training**

- Dataset: Waveform data
- Target: High-quality audio generation
- Duration: 2-3 weeks on GPU

### Hardware Requirements

**Training:**

- GPU: NVIDIA RTX 3080 or better (24GB VRAM)
- RAM: 32GB
- Storage: 100GB (datasets + checkpoints)
- Time: 8-12 weeks total

**Inference:**

- CPU: Acceptable but slow (1-2s per sentence)
- GPU: Recommended for real-time (200-500ms)
- RAM: 8GB minimum
- Latency: 500ms target (CPU), 200ms target (GPU)

---

## Alternative: Transformer-Based Models

### ASR: Conformer

**Advantages:**

- Better accuracy than CTC
- Better handling of long sequences
- State-of-the-art performance

**Disadvantages:**

- More complex to implement
- Higher computational cost
- Requires more training data

**Recommendation:** Start with CTC, migrate to Conformer later

### TTS: VITS

**Advantages:**

- End-to-end (no separate vocoder)
- Faster inference
- Better quality

**Disadvantages:**

- More complex to implement
- Requires more training data
- Higher computational cost

**Recommendation:** Start with Tacotron 2, migrate to VITS later

---

## Model Training Timeline

### Phase 1: Dataset Collection (4-6 weeks)

- Investigate dataset licenses
- Download and process datasets
- Custom data collection if needed
- Data cleaning and normalization

### Phase 2: ASR Pretraining (6-8 weeks)

- English pretraining on LibriSpeech
- Bengali fine-tuning
- Mixed training
- Validation and testing

### Phase 3: TTS Training (8-12 weeks)

- English pretraining on LJSpeech
- Bengali fine-tuning
- Vocoder training
- Validation and testing

### Phase 4: Integration (4-6 weeks)

- Model packaging
- API integration
- Performance optimization
- End-to-end testing

**Total Estimated Time:** 22-32 weeks (5-8 months)

---

## Risk Assessment

### Dataset Licensing Risks

**Risk:** Dataset license prohibits commercial use
**Mitigation:** Verify licenses before use, use custom data collection

### Data Quality Risks

**Risk:** Insufficient or low-quality data
**Mitigation:** Data augmentation, synthetic data generation

### Training Hardware Risks

**Risk:** Insufficient GPU resources
**Mitigation:** Cloud GPU rental (AWS/GCP/Colab Pro), optimization for CPU

### Model Quality Risks

**Risk:** Model doesn't meet quality targets
**Mitigation:** Iterative training, hyperparameter tuning, architecture iteration

### Timeline Risks

**Risk:** Training takes longer than estimated
**Mitigation:** Buffer in timeline, parallel training where possible

---

## Classification

| Component              | Classification                  |
| ---------------------- | ------------------------------- |
| ASR Model Architecture | PROPOSED                        |
| ASR Datasets           | NOT ACQUIRED - Must Investigate |
| ASR Training Pipeline  | PROPOSED                        |
| TTS Model Architecture | PROPOSED                        |
| TTS Datasets           | NOT ACQUIRED - Must Investigate |
| TTS Training Pipeline  | PROPOSED                        |
| Dataset Licensing      | NOT VERIFIED - Must Investigate |
| Hardware Requirements  | ESTIMATED                       |
| Training Timeline      | ESTIMATED                       |

---

**Strategy Document Completed:** 2026-11-20
**Next Phase:** 2050 Universe Visual Architecture
