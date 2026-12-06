"""
Core-04 Knowledge Training Configuration
BongChat dataset with Bengali knowledge/conversation
"""
import torch
from dataclasses import dataclass
from typing import Optional

@dataclass
class Core04TrainingConfig:
    """Core-04 Knowledge Training Configuration"""
    
    # Model
    model_id: str = "nexus-core-04"
    model_params: int = 33681216  # 33M
    checkpoint_path: str = "packages/ai-core/models/checkpoints_core04_sft_v3/checkpoint_final.pt"
    fresh_init: bool = True  # Fresh initialization (UNKNOWN original provenance)
    
    # Dataset
    dataset_path: str = "packages/data/prepared/core04_knowledge_train.jsonl"
    val_path: str = "packages/data/prepared/core04_knowledge_val.jsonl"
    test_path: str = "packages/data/prepared/core04_knowledge_test.jsonl"
    
    # Language limitation
    language: str = "Bengali"  # Bengali-only (no English data)
    
    # Training hyperparameters (Colab T4)
    batch_size: int = 4
    sequence_length: int = 512
    gradient_accumulation: int = 8  # Effective batch = 32
    learning_rate: float = 3e-5
    weight_decay: float = 0.01
    epochs: int = 5
    max_steps: int = 2500
    warmup_steps: int = 100
    
    # Training hyperparameters (CPU fallback)
    cpu_batch_size: int = 1
    cpu_sequence_length: int = 256
    cpu_gradient_accumulation: int = 32  # Effective batch = 32
    cpu_learning_rate: float = 2e-5
    cpu_epochs: int = 10
    cpu_max_steps: int = 8000
    
    # Validation
    validation_every: int = 100
    early_stopping_patience: int = 3
    
    # Checkpointing
    save_every: int = 500
    output_dir: str = "runs/core04_knowledge_run1"
    drive_dir: str = "/content/drive/MyDrive/NexusAI/checkpoints/core04"
    
    # Hardware
    device: str = "cuda"
    use_amp: bool = True
    
    # Safety
    max_grad_norm: float = 1.0
    min_lr: float = 1e-7
    
    # Note: Bengali-only limitation
    language_limitation: str = "Bengali-only (no English data available)"

# CPU fallback configuration
CPU_CONFIG = Core04TrainingConfig(
    batch_size=1,
    sequence_length=256,
    gradient_accumulation=32,
    learning_rate=2e-5,
    epochs=10,
    max_steps=8000,
    use_amp=False
)
