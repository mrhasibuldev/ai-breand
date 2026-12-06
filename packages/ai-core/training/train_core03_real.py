#!/usr/bin/env python3
"""
Core-03 Math Training Entry Point

Uses actual NexusAI architecture with Core-03 configuration.
"""
import torch
import sys
import os
from torch.utils.data import DataLoader
from torch.optim import AdamW

# Add paths
ai_core_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ai_core_dir)
sys.path.insert(0, os.path.join(ai_core_dir, "models"))
sys.path.insert(0, os.path.join(ai_core_dir, "training_bundle", "NexusAI_Complete_Training_Bundle_V3"))

from nexusai_core_03.config.model_config import NexusAICore03Config
from training_bundle.NexusAI_Complete_Training_Bundle_V3.training.transformer import NexusAICore01
from training_bundle.NexusAI_Complete_Training_Bundle_V3.training.tokenizer_interface import NexusAITokenizer
from training_bundle.NexusAI_Complete_Training_Bundle_V3.training.dataset import DatasetLoader
from model_loader import load_core03_model
from sft_training_adapter import SFTTrainingAdapter


def main():
    """Main training function for Core-03"""
    print("="*80)
    print("NEXUSAI CORE-03 MATH TRAINING")
    print("="*80)

    # Load configuration
    config = NexusAICore03Config()
    config_dict = config.to_dict()

    print(f"\nModel Configuration:")
    print(f"  Name: {config.model_name}")
    print(f"  Version: {config.model_version}")
    print(f"  Parameters (estimated): {config.estimated_parameter_count():,}")
    print(f"  Vocab Size: {config.vocab_size}")
    print(f"  d_model: {config.d_model}")
    print(f"  Layers: {config.n_layers}")
    print(f"  Heads: {config.n_heads}")
    print(f"  Max Length: {config.max_len}")

    # Device
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"\nDevice: {device}")

    # Initialize model with Core-03 config
    model, adapter_config = load_core03_model()
    model = model.to(device)

    actual_params = model.count_parameters()
    print(f"Actual Parameters: {actual_params:,}")

    # Tokenizer
    tokenizer_path = config.tokenizer_path or os.path.join(ai_core_dir, "training_bundle", "NexusAI_Complete_Training_Bundle_V3", "tokenizer", "bpe_8k", "sp_bpe_8k.model")
    print(f"\nTokenizer: {tokenizer_path}")

    # Dataset
    dataset_path = os.path.join(ai_core_dir, "..", "data", "prepared", "core03_math_train.jsonl")
    val_path = os.path.join(ai_core_dir, "..", "data", "prepared", "core03_math_val.jsonl")

    print(f"\nDataset:")
    print(f"  Train: {dataset_path}")
    print(f"  Val: {val_path}")

    # Check if dataset exists
    if not os.path.exists(dataset_path):
        print(f"ERROR: Dataset not found: {dataset_path}")
        return

    # Output directory
    output_dir = os.path.join(ai_core_dir, "models", "checkpoints_core03_sft_v3")
    print(f"\nOutput Directory: {output_dir}")

    # Initialize adapter with SafeTrainingEngine
    print("\nInitializing SafeTrainingEngine...")
    adapter = SFTTrainingAdapter(
        model=model,
        config=config_dict,
        tokenizer_path=tokenizer_path,
        output_dir=output_dir,
        device=device,
        run_id="core03_math_sft",
        tokenizer_config=adapter_config
    )

    print("SafeTrainingEngine initialized successfully!")
    print("Training is ready to start.")

    # Note: Actual training requires explicit approval
    print("\n" + "="*80)
    print("READY FOR TRAINING")
    print("="*80)
    print("Training is configured and ready.")
    print("Use the Colab notebook with approval gate to start training.")
    print("="*80)


if __name__ == "__main__":
    main()
