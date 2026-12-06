"""
Core-02 Instruction Training Configuration
BongChat dataset with 80.1% reasoning examples
"""
import torch
from dataclasses import dataclass
from typing import Optional

@dataclass
class Core02TrainingConfig:
    """Core-02 Instruction Training Configuration"""
    
    # Model
    model_id: str = "nexus-core-02"
    model_params: int = 20544320  # 20M
    checkpoint_path: str = "packages/ai-core/models/checkpoints_core02_sft_v2/checkpoint_final.pt"
    fresh_init: bool = True  # Fresh initialization (UNKNOWN original provenance)
    
    # Dataset
    dataset_path: str = "packages/data/prepared/core02_reasoning_train.jsonl"
    val_path: str = "packages/data/prepared/core02_reasoning_val.jsonl"
    test_path: str = "packages/data/prepared/core02_reasoning_test.jsonl"
    
    # Classification (from audit)
    genuine_reasoning_pct: float = 0.801  # 80.1%
    categories: dict = None  # Will be loaded from audit report
    
    # Training hyperparameters (Colab T4)
    batch_size: int = 4
    sequence_length: int = 512
    gradient_accumulation: int = 8  # Effective batch = 32
    learning_rate: float = 3e-5
    weight_decay: float = 0.01
    epochs: int = 5
    max_steps: int = 2000
    warmup_steps: int = 100
    
    # Training hyperparameters (CPU fallback)
    cpu_batch_size: int = 1
    cpu_sequence_length: int = 256
    cpu_gradient_accumulation: int = 32  # Effective batch = 32
    cpu_learning_rate: float = 2e-5
    cpu_epochs: int = 10
    cpu_max_steps: int = 6000
    
    # Validation
    validation_every: int = 100
    early_stopping_patience: int = 3
    
    # Checkpointing
    save_every: int = 500
    output_dir: str = "runs/core02_instruction_run1"
    drive_dir: str = "/content/drive/MyDrive/NexusAI/checkpoints/core02"
    
    # Hardware
    device: str = "cuda"
    use_amp: bool = True
    
    # Safety
    max_grad_norm: float = 1.0
    min_lr: float = 1e-7
    
    # Note: NOT a pure reasoning specialist
    model_type: str = "instruction_following_with_reasoning_component"

# CPU fallback configuration
CPU_CONFIG = Core02TrainingConfig(
    batch_size=1,
    sequence_length=256,
    gradient_accumulation=32,
    learning_rate=2e-5,
    epochs=10,
    max_steps=6000,
    use_amp=False
)
