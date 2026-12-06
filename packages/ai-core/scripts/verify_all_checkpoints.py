"""
NexusAI Checkpoint Verification and Integrity Report

Comprehensive verification of all available checkpoints to establish exact current state.
"""

import torch
import json
from pathlib import Path
from collections import defaultdict

def load_checkpoint_info(checkpoint_path):
    """Load checkpoint and extract metadata"""
    try:
        checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
        
        info = {
            "path": str(checkpoint_path),
            "size_mb": checkpoint_path.stat().st_size / (1024 * 1024),
            "keys": list(checkpoint.keys())
        }
        
        # Get parameter count
        if "model_state_dict" in checkpoint:
            state_dict = checkpoint["model_state_dict"]
            param_count = sum(p.numel() for p in state_dict.values())
            info["parameter_count"] = param_count
        else:
            # Raw state dict
            param_count = sum(p.numel() for p in checkpoint.values())
            info["parameter_count"] = param_count
        
        # Get metadata
        if "config" in checkpoint:
            info["config"] = checkpoint["config"]
        if "step" in checkpoint:
            info["step"] = checkpoint["step"]
        if "epoch" in checkpoint:
            info["epoch"] = checkpoint["epoch"]
        if "train_loss" in checkpoint:
            info["train_loss"] = checkpoint["train_loss"]
        if "val_loss" in checkpoint:
            info["val_loss"] = checkpoint["val_loss"]
        if "model_status" in checkpoint:
            info["model_status"] = checkpoint["model_status"]
        
        return info
    except Exception as e:
        return {
            "path": str(checkpoint_path),
            "error": str(e)
        }

def main():
    print("="*70)
    print("NEXUSAI CHECKPOINT VERIFICATION AND INTEGRITY REPORT")
    print("="*70)
    
    models_dir = Path("C:/Users/Nusaiba/Desktop/Ai Breand/packages/ai-core/models")
    
    # Find all .pt files
    checkpoint_files = list(models_dir.rglob("*.pt"))
    
    print(f"\nFound {len(checkpoint_files)} checkpoint files\n")
    
    # Group by directory
    checkpoints_by_dir = defaultdict(list)
    for cp in checkpoint_files:
        checkpoints_by_dir[cp.parent.name].append(cp)
    
    # Analyze each checkpoint
    all_checkpoints = []
    
    for dir_name, files in sorted(checkpoints_by_dir.items()):
        print(f"\n{'='*70}")
        print(f"Directory: {dir_name}")
        print(f"{'='*70}")
        
        for cp_file in sorted(files):
            info = load_checkpoint_info(cp_file)
            all_checkpoints.append(info)
            
            print(f"\nFile: {cp_file.name}")
            print(f"  Size: {info.get('size_mb', 0):.1f} MB")
            
            if "error" in info:
                print(f"  ERROR: {info['error']}")
                continue
            
            print(f"  Parameter count: {info.get('parameter_count', 0):,}")
            print(f"  Keys: {info.get('keys', [])}")
            
            if "config" in info:
                cfg = info["config"]
                print(f"  Config: d_model={cfg.get('d_model')}, n_layers={cfg.get('n_layers')}, n_heads={cfg.get('n_heads')}")
            
            if "step" in info:
                print(f"  Step: {info['step']}")
            if "epoch" in info:
                print(f"  Epoch: {info['epoch']}")
            if "train_loss" in info:
                print(f"  Train Loss: {info['train_loss']}")
            if "val_loss" in info:
                print(f"  Val Loss: {info['val_loss']}")
            if "model_status" in info:
                print(f"  Status: {info['model_status']}")
    
    # Summary
    print(f"\n{'='*70}")
    print("CHECKPOINT SUMMARY")
    print(f"{'='*70}")
    
    # Group by parameter count
    param_groups = defaultdict(list)
    for cp in all_checkpoints:
        if "parameter_count" in cp:
            param_groups[cp["parameter_count"]].append(cp)
    
    print(f"\nParameter count groups:")
    for param_count, checkpoints in sorted(param_groups.items()):
        print(f"  {param_count:,} parameters: {len(checkpoints)} checkpoints")
        for cp in checkpoints:
            print(f"    - {Path(cp['path']).parent.name}/{Path(cp['path']).name}")
    
    # Identify 34.54M checkpoint
    target_params = 34543424
    found_34m = [cp for cp in all_checkpoints if cp.get("parameter_count") == target_params]
    
    print(f"\n34.54M checkpoints found: {len(found_34m)}")
    if found_34m:
        for cp in found_34m:
            print(f"  - {cp['path']}")
    else:
        print("  NOT FOUND LOCALLY")
        print("  Location: Google Drive (/content/drive/MyDrive/NexusAI/Training/nexusai_24M_correct_20261126_1738)")
    
    # Identify largest checkpoint
    largest = max(all_checkpoints, key=lambda x: x.get("parameter_count", 0), default=None)
    if largest:
        print(f"\nLargest checkpoint locally available:")
        print(f"  Path: {largest['path']}")
        print(f"  Parameters: {largest.get('parameter_count', 0):,}")
        print(f"  Size: {largest.get('size_mb', 0):.1f} MB")

if __name__ == "__main__":
    main()
