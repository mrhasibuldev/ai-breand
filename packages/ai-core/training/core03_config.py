"""
Core-03 Math Training Configuration
GSM8K dataset with step-by-step solutions
"""
import torch
from dataclasses import dataclass
from typing import Optional

@dataclass
class Core03TrainingConfig:
    """Core-03 Math Training Configuration"""
    
    # Model
    model_id: str = "nexus-core-03"
    model_params: int = 8842560  # 8.8M
    checkpoint_path: str = "packages/ai-core/models/checkpoints_core03_sft_v2/checkpoint_final.pt"
    fresh_init: bool = True  # Fresh initialization (UNKNOWN original provenance)
    
    # Dataset
    dataset_path: str = "packages/data/prepared/core03_math_train.jsonl"
    val_path: str = "packages/data/prepared/core03_math_val.jsonl"
    test_path: str = "packages/data/prepared/core03_math_test.jsonl"
    benchmark_path: str = "packages/data/normalized/gsm8k_test.jsonl"  # Untouched benchmark
    
    # Training hyperparameters (Colab T4)
    batch_size: int = 8
    sequence_length: int = 512
    gradient_accumulation: int = 4  # Effective batch = 32
    learning_rate: float = 5e-5
    weight_decay: float = 0.01
    epochs: int = 5
    max_steps: int = 2000
    warmup_steps: int = 100
    
    # Training hyperparameters (CPU fallback)
    cpu_batch_size: int = 2
    cpu_sequence_length: int = 256
    cpu_gradient_accumulation: int = 16  # Effective batch = 32
    cpu_learning_rate: float = 3e-5
    cpu_epochs: int = 10
    cpu_max_steps: int = 5000
    
    # Validation
    validation_every: int = 100
    early_stopping_patience: int = 3  # Checkpoints
    
    # Checkpointing
    save_every: int = 500
    output_dir: str = "runs/core03_math_run1"
    drive_dir: str = "/content/drive/MyDrive/NexusAI/checkpoints/core03"
    
    # Hardware
    device: str = "cuda"  # Will be set based on availability
    use_amp: bool = True  # Mixed precision
    
    # Safety
    max_grad_norm: float = 1.0
    min_lr: float = 1e-7
    
    # Evaluation
    generate_samples: int = 10
    eval_batch_size: int = 8

# CPU fallback configuration
CPU_CONFIG = Core03TrainingConfig(
    batch_size=2,
    sequence_length=256,
    gradient_accumulation=16,
    learning_rate=3e-5,
    epochs=10,
    max_steps=5000,
    use_amp=False  # CPU doesn't support AMP
)
