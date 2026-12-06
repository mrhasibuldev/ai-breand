"""
NexusAI Core-01 Medium Configuration
Target: ~35M parameters
Architecture: 12L/512d/16h
"""

import torch
import torch.nn as nn
from typing import Optional
import math

# Copy the base config structure
class NexusAICore01MediumConfig:
    """Configuration for Core-01 Medium (~35M params)"""

    # Model name and version
    model_name = "NexusAI-Core-01-Medium"
    model_version = "0.1.0"

    # Architecture
    n_layers = 12  # Increased from 6
    d_model = 512  # Increased from 256
    n_heads = 16  # Increased from 8
    d_ff = 2048  # Increased from 1024 (4x d_model)

    # Vocabulary and context
    vocab_size = 8000
    max_len = 512

    # Positional encoding
    positional_encoding = "sinusoidal"

    # Regularization
    dropout = 0.1

    # Initialization
    weight_init_std = 0.02

    # Training configuration
    batch_size = 4  # Reduced for larger model
    learning_rate = 1e-4  # Reduced for larger model
    weight_decay = 0.01
    grad_clip = 1.0
    warmup_steps = 500  # Increased for larger model
    precision = "fp16"
    gradient_accumulation_steps = 8  # Increased to maintain effective batch size
    checkpoint_interval_steps = 500
    eval_interval_steps = 500
    device = "auto"
    random_seed = 42

    # Generation
    max_new_tokens = 256
    temperature = 0.8
    top_k = 50
    top_p = 0.9
    repetition_penalty = 1.0

    # Special tokens
    pad_id = 0
    unk_id = 1
    bos_id = 2
    eos_id = 3

    # Tokenizer path (empty = use default)
    tokenizer_path = ""

    # Resume checkpoint (empty = no resume)
    resume_checkpoint = ""

    def estimated_parameter_count(self) -> int:
        """Estimate total trainable parameters"""
        # Token embedding
        embedding_params = self.vocab_size * self.d_model

        # Positional encoding (buffer, not param, but calculated for reference)
        pe_params = self.max_len * self.d_model

        # Per transformer layer
        # Attention: Q, K, V, O projections (4 * d_model * d_model)
        attn_params = 4 * self.d_model * self.d_model

        # FFN: 2 linear layers (d_model * d_ff + d_ff * d_model)
        ffn_params = 2 * self.d_model * self.d_ff

        # Layer norm: 2 layers * 2 * d_model (weight + bias)
        ln_params = 2 * 2 * self.d_model

        per_layer = attn_params + ffn_params + ln_params
        all_layers = self.n_layers * per_layer

        # Output layer
        output_params = self.d_model * self.vocab_size + self.vocab_size

        total = embedding_params + all_layers + output_params
        return total


if __name__ == "__main__":
    config = NexusAICore01MediumConfig()
    params = config.estimated_parameter_count()

    print("=" * 60)
    print("NexusAI Core-01 Medium Configuration")
    print("=" * 60)
    print(f"Layers: {config.n_layers}")
    print(f"d_model: {config.d_model}")
    print(f"n_heads: {config.n_heads}")
    print(f"d_ff: {config.d_ff}")
    print(f"vocab_size: {config.vocab_size}")
    print(f"max_len: {config.max_len}")
    print(f"")
    print(f"Estimated parameters: {params:,}")
    print(f"Target: ~35M")
    print(f"")
    print(f"VRAM estimate (FP16 training):")
    model_gb = params * 2 / 1e9  # params * 2 bytes
    opt_gb = model_gb  # AdamW
    grad_gb = model_gb  # gradients
    act_gb = params * 4 / 1e9 / 512  # activations (rough)
    total_gb = model_gb + opt_gb + grad_gb + act_gb
    print(f"  Model: {model_gb:.1f}GB")
    print(f"  Optimizer: {opt_gb:.1f}GB")
    print(f"  Gradients: {grad_gb:.1f}GB")
    print(f"  Activations: {act_gb:.1f}GB")
    print(f"  Total: {total_gb:.1f}GB")
    print(f"")
    print(f"T4 VRAM: 15.6GB")
    print(f"Status: {'SAFE' if total_gb < 15 else 'RISK'}")
