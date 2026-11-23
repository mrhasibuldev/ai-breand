# NexusAI Live Voice Hardware and Compute Plan

**Date:** 2026-11-20
**Plan Type:** Hardware and Compute Requirements
**Status:** PROPOSED (READ-ONLY Planning Document)

---

## Executive Summary

The Live Voice system requires significant computational resources for model training and modest resources for inference. This plan provides realistic hardware estimates for each development stage.

---

## Training Hardware Requirements

### ASR Model Training

**Minimum Requirements:**

- GPU: NVIDIA RTX 3080 (24GB VRAM)
- CPU: 8-core CPU (Intel i7 or AMD Ryzen 7)
- RAM: 32GB DDR4
- Storage: 200GB SSD
- Power: 750W PSU

**Recommended Requirements:**

- GPU: NVIDIA RTX 4090 (24GB VRAM)
- CPU: 16-core CPU (Intel i9 or AMD Ryzen 9)
- RAM: 64GB DDR4
- Storage: 500GB NVMe SSD
- Power: 1000W PSU

**Training Time:**

- English pretraining: 1-2 weeks
- Bengali fine-tuning: 2-3 weeks
- Mixed training: 2-3 weeks
- Total: 6-8 weeks

**Cloud Alternatives:**

- AWS p3.2xlarge (V100, 16GB)
- GCP n1-standard-8 + V100
- Colab Pro (limited but free tier available)

### TTS Model Training

**Minimum Requirements:**

- GPU: NVIDIA RTX 3080 (24GB VRAM)
- CPU: 8-core CPU
- RAM: 32GB DDR4
- Storage: 100GB SSD
- Power: 750W PSU

**Recommended Requirements:**

- GPU: NVIDIA RTX 4090 (24GB VRAM)
- CPU: 16-core CPU
- RAM: 64GB DDR4
- Storage: 200GB NVMe SSD
- Power: 1000W PSU

**Training Time:**

- English pretraining: 1-2 weeks
- Bengali fine-tuning: 2-3 weeks
- Vocoder training: 2-3 weeks
- Total: 8-12 weeks

**Cloud Alternatives:**

- AWS p3.2xlarge (V100, 16GB)
- GCP n1-standard-8 + V100
- Colab Pro

---

## Inference Hardware Requirements

### CPU-Only Inference (Acceptable)

**Minimum Requirements:**

- CPU: 6-core CPU (Intel i5 or AMD Ryzen 5)
- RAM: 8GB DDR4
- Storage: 50GB SSD
- No GPU required

**Performance:**

- ASR latency: 500-1000ms
- TTS latency: 1000-2000ms
- Total round-trip: 2-4 seconds

**Use Case:** Low-end devices, users without GPU

### GPU-Accelerated Inference (Recommended)

**Minimum Requirements:**

- GPU: NVIDIA GTX 1660 (6GB VRAM)
- CPU: 6-core CPU
- RAM: 8GB DDR4
- Storage: 50GB SSD

**Performance:**

- ASR latency: 200-300ms
- TTS latency: 300-500ms
- Total round-trip: 1-1.5 seconds

**Use Case:** Mid-range devices, desktop users

### High-Performance Inference (Ideal)

**Recommended Requirements:**

- GPU: NVIDIA RTX 3060 (12GB VRAM)
- CPU: 8-core CPU
- RAM: 16GB DDR4
- Storage: 100GB NVMe SSD

**Performance:**

- ASR latency: 100-200ms
- TTS latency: 200-300ms
- Total round-trip: 500-800ms

**Use Case:** High-end devices, optimal experience

---

## Browser Hardware Requirements

### Minimum Browser Requirements

**CPU:** Dual-core 1.5GHz
**RAM:** 4GB
**GPU:** Integrated graphics
**Browser:** Chrome 90+, Firefox 88+, Safari 14+
**Audio:** Microphone required

**Visual Quality:** Low (Canvas 2D fallback)
**Frame Rate:** 24 FPS target

### Recommended Browser Requirements

**CPU:** Quad-core 2.0GHz
**RAM:** 8GB
**GPU:** Discrete GPU (WebGL 2.0 support)
**Browser:** Chrome 100+, Firefox 95+, Safari 15+
**Audio:** Microphone required

**Visual Quality:** Medium (WebGL)
**Frame Rate:** 60 FPS target

### Ideal Browser Requirements

**CPU:** 6-core 2.5GHz
**RAM:** 16GB
**GPU:** Modern GPU (WebGL 2.0, WebGPU support)
**Browser:** Latest Chrome/Firefox/Safari
**Audio:** Microphone required

**Visual Quality:** High (WebGL + post-processing)
**Frame Rate:** 60 FPS target

---

## Server Hardware Requirements

### ML Service Server

**Minimum:**

- CPU: 8-core CPU
- RAM: 16GB
- Storage: 200GB SSD
- GPU: Optional (for faster inference)

**Recommended:**

- CPU: 16-core CPU
- RAM: 32GB
- Storage: 500GB NVMe SSD
- GPU: NVIDIA RTX 3060 (12GB VRAM)

**Estimated Load:**

- 10 concurrent voice sessions (CPU-only)
- 50 concurrent voice sessions (GPU-accelerated)

### API Server

**Minimum:**

- CPU: 4-core CPU
- RAM: 8GB
- Storage: 50GB SSD

**Recommended:**

- CPU: 8-core CPU
- RAM: 16GB
- Storage: 100GB NVMe SSD

**Estimated Load:**

- 100 concurrent users
- 1000 requests/minute

---

## Model Size and Memory

### ASR Model

**Parameters:** 50M
**Model Size:** ~200MB (FP32), ~50MB (INT8 quantized)
**Runtime Memory:** ~500MB (FP32), ~200MB (INT8)

### TTS Model

**Parameters:** 50M (30M encoder + 20M vocoder)
**Model Size:** ~200MB (FP32), ~50MB (INT8 quantized)
**Runtime Memory:** ~500MB (FP32), ~200MB (INT8)

### Total Model Memory

**FP32:** ~1GB
**INT8 Quantized:** ~400MB

---

## Quantization Strategy

### Initial Deployment

**Format:** FP32 (no quantization)
**Rationale:** Ensure quality, no quantization artifacts
**Memory:** ~1GB

### Future Optimization

**Format:** INT8 quantization
**Rationale:** Reduce memory, improve CPU performance
**Memory:** ~400MB
**Performance:** 2-3x faster CPU inference
**Quality Impact:** Minimal (< 1% WER degradation expected)

---

## Free or Low-Cost Training Resources

### Google Colab

**Free Tier:**

- GPU: Tesla T4 (16GB VRAM)
- Limit: 12 hours/session
- Storage: Temporary
- Use Case: Prototyping, small experiments

**Pro Tier:**

- GPU: Tesla T4, V100, A100
- Cost: ~$10/month
- Use Case: Full training runs

### Kaggle Notebooks

**Free Tier:**

- GPU: Tesla T4 (16GB VRAM)
- Limit: 30 hours/week
- Storage: 20GB
- Use Case: Prototyping, small experiments

### Local Training

**Cost:** One-time hardware purchase

- RTX 3080: ~$700-800
- RAM: ~$100-200
- Storage: ~$50-100
- Total: ~$850-1100

**Use Case:** Full training, unlimited time

---

## Distributed Training Possibilities

### Data Parallelism

**Approach:** Split batch across multiple GPUs
**Requirements:** 2-4 GPUs
**Speedup:** 1.5-2x
**Complexity:** Low

### Model Parallelism

**Approach:** Split model across multiple GPUs
**Requirements:** 2-4 GPUs
**Speedup:** 1.5-2x
**Complexity:** High

**Recommendation:** Start with single GPU, distributed training only if single GPU insufficient

---

## Checkpoint Portability

### Checkpoint Format

**Format:** PyTorch .pt file
**Metadata:** Model config, training state, SHA-256
**Provenance:** Training run ID, dataset version, hyperparameters

### Portability

**Cross-Platform:** PyTorch checkpoints are cross-platform
**GPU to CPU:** Model can be loaded on CPU (map_location='cpu')
**CPU to GPU:** Model can be loaded on GPU

---

## Hardware Estimates by Development Stage

### Phase 2: Dataset Acquisition

**Hardware:** CPU-only
**Storage:** 200GB
**RAM:** 16GB
**Duration:** 4-6 weeks

### Phase 3: ASR Training

**Hardware:** GPU (RTX 3080 or better)
**RAM:** 32GB
**Storage:** 200GB
**Duration:** 6-8 weeks

### Phase 4: TTS Training

**Hardware:** GPU (RTX 3080 or better)
**RAM:** 32GB
**Storage:** 100GB
**Duration:** 8-12 weeks

### Phase 5-11: Development

**Hardware:** CPU + optional GPU
**RAM:** 16GB
**Storage:** 100GB
**Duration:** 24-32 weeks

---

## Cost Estimates

### Hardware Purchase (One-Time)

**Minimum Training Setup:**

- RTX 3080: $800
- 32GB RAM: $150
- 500GB SSD: $100
- Total: ~$1050

**Recommended Training Setup:**

- RTX 4090: $1600
- 64GB RAM: $300
- 1TB NVMe SSD: $200
- Total: ~$2100

### Cloud Training (Recurring)

**Colab Pro:**

- Cost: $10/month
- Duration: 6-8 months
- Total: ~$60-80

**AWS/GCP:**

- p3.2xlarge: ~$3/hour
- 8 hours/day, 30 days: ~$720/month
- Duration: 6-8 months
- Total: ~$4300-5700

**Recommendation:** Local hardware purchase is more cost-effective for long-term development

---

## Classification

| Component                 | Classification     |
| ------------------------- | ------------------ |
| ASR Training Hardware     | ESTIMATED          |
| TTS Training Hardware     | ESTIMATED          |
| CPU-Only Inference        | ESTIMATED          |
| GPU-Accelerated Inference | ESTIMATED          |
| Browser Requirements      | ESTIMATED          |
| Server Requirements       | ESTIMATED          |
| Model Size                | ESTIMATED          |
| Quantization Strategy     | PROPOSED           |
| Free Training Resources   | INVESTIGATED       |
| Distributed Training      | PROPOSED (Future)  |
| Checkpoint Portability    | VERIFIED (PyTorch) |
| Cost Estimates            | ESTIMATED          |

---

**Hardware and Compute Plan Completed:** 2026-11-20
**Next Phase:** Testing and Acceptance Plan
