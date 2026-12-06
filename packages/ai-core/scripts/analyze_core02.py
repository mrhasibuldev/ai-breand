"""
Core-02 Checkpoint Analysis

Analyze whether Core-02 (20.54M parameters) can be used as a multilingual SFT starting point.
"""

import torch
from pathlib import Path

def analyze_core02():
    checkpoint_path = Path("C:/Users/Nusaiba/Desktop/Ai Breand/packages/ai-core/models/checkpoints_core02_sft_v2/checkpoint_final.pt")
    
    print("="*70)
    print("CORE-02 CHECKPOINT ANALYSIS")
    print("="*70)
    
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
    
    print(f"\nCheckpoint keys: {list(checkpoint.keys())}")
    
    if "config" in checkpoint:
        cfg = checkpoint["config"]
        print(f"\nConfiguration:")
        print(f"  d_model: {cfg.get('d_model')}")
        print(f"  n_layers: {cfg.get('n_layers')}")
        print(f"  n_heads: {cfg.get('n_heads')}")
        print(f"  d_ff: {cfg.get('d_ff')}")
        print(f"  vocab_size: {cfg.get('vocab_size')}")
        print(f"  max_len: {cfg.get('max_len')}")
    
    if "global_step" in checkpoint:
        print(f"\nGlobal step: {checkpoint['global_step']}")
    
    if "model_status" in checkpoint:
        print(f"Model status: {checkpoint['model_status']}")
    
    if "dataset" in checkpoint:
        print(f"Dataset: {checkpoint['dataset']}")
    
    if "training" in checkpoint:
        print(f"Training info: {checkpoint['training']}")
    
    # Calculate parameter count
    if "model_state_dict" in checkpoint:
        state_dict = checkpoint["model_state_dict"]
        param_count = sum(p.numel() for p in state_dict.values())
        print(f"\nActual parameter count: {param_count:,}")
        print(f"Target 34.54M: 34,543,424")
        print(f"Difference: {param_count - 34543424:,}")
        
        # Check if d_model matches target
        if cfg.get('d_model') == 384:
            print("\nVerdict: MATCHING d_model (384) - Can be extended to 34.54M")
        else:
            print(f"\nVerdict: DIFFERENT d_model ({cfg.get('d_model')})")

if __name__ == "__main__":
    analyze_core02()
