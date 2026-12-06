"""
Check Training Bundle Checkpoints for 34.54M Model
"""

import torch
from pathlib import Path

def check_training_bundle_checkpoints():
    base_dir = Path("C:/Users/Nusaiba/Desktop/Ai Breand/packages/ai-core/training_bundle")
    
    for cp_file in base_dir.rglob("checkpoint_final.pt"):
        print(f"\n{'='*70}")
        print(f"Checking: {cp_file}")
        print(f"{'='*70}")
        
        try:
            checkpoint = torch.load(cp_file, map_location="cpu", weights_only=False)
            
            if "model_state_dict" in checkpoint:
                state_dict = checkpoint["model_state_dict"]
                param_count = sum(p.numel() for p in state_dict.values())
            else:
                param_count = sum(p.numel() for p in checkpoint.values())
            
            print(f"Parameter count: {param_count:,}")
            
            if "config" in checkpoint:
                cfg = checkpoint["config"]
                print(f"Config: d_model={cfg.get('d_model')}, n_layers={cfg.get('n_layers')}, n_heads={cfg.get('n_heads')}")
            
            if param_count == 34543424:
                print("\n*** FOUND 34.54M CHECKPOINT ***")
            elif abs(param_count - 34543424) < 1000000:
                print(f"\n*** CLOSE MATCH (diff: {param_count - 34543424:,}) ***")
            
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    check_training_bundle_checkpoints()
