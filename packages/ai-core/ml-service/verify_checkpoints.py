#!/usr/bin/env python3
"""
Checkpoint Verification Script
Verify checkpoint integrity and compatibility
"""
import json
import os
import sys
import io
import hashlib
import torch
from pathlib import Path

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

def compute_checksum(path):
    """Compute SHA-256 checksum"""
    sha256 = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            sha256.update(chunk)
    return sha256.hexdigest()

def verify_checkpoint(checkpoint_path, model_id):
    """Verify checkpoint integrity and compatibility"""
    print("="*80)
    print(f"CHECKPOINT VERIFICATION: {model_id}")
    print("="*80)
    
    if not Path(checkpoint_path).exists():
        print(f"Checkpoint NOT found: {checkpoint_path}")
        return {"status": "NOT_FOUND"}
    
    # Compute checksum
    checksum = compute_checksum(checkpoint_path)
    print(f"SHA-256: {checksum[:16]}...")
    
    # Try to load checkpoint
    try:
        checkpoint = torch.load(checkpoint_path, map_location='cpu')
        print(f"Checkpoint loaded successfully")
        
        # Check if it's a state_dict
        if isinstance(checkpoint, dict):
            print(f"Type: state_dict")
            print(f"Keys: {list(checkpoint.keys())[:10]}...")
        else:
            print(f"Type: {type(checkpoint)}")
        
        return {
            "status": "PASS",
            "checksum": checksum,
            "loaded": True
        }
    except Exception as e:
        print(f"Failed to load checkpoint: {e}")
        return {
            "status": "LOAD_ERROR",
            "checksum": checksum,
            "error": str(e)
        }

def main():
    base_dir = Path(__file__).parent.parent.parent.parent  # Go up to project root
    
    checkpoints = {
        "core03": base_dir / "packages/ai-core/models/checkpoints_core03_sft_v2/checkpoint_final.pt",
        "core02": base_dir / "packages/ai-core/models/checkpoints_core02_sft_v2/checkpoint_final.pt",
        "core04": base_dir / "packages/ai-core/models/checkpoints_core04_sft_v3/checkpoint_final.pt"
    }
    
    results = {}
    for model_id, path in checkpoints.items():
        results[model_id] = verify_checkpoint(path, model_id)
    
    print("\n" + "="*80)
    print("CHECKPOINT VERIFICATION SUMMARY")
    print("="*80)
    for model_id, result in results.items():
        print(f"{model_id}: {result['status']}")
    
    return results

if __name__ == "__main__":
    main()
