"""
Core-02 Detailed Verification

Verify all aspects of Core-02 checkpoint for multilingual SFT suitability.
"""

import torch
from pathlib import Path

def verify_core02():
    checkpoint_path = Path("C:/Users/Nusaiba/Desktop/Ai Breand/packages/ai-core/models/checkpoints_core02_sft_v2/checkpoint_final.pt")
    
    print("="*70)
    print("CORE-02 DETAILED VERIFICATION")
    print("="*70)
    
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
    
    print(f"\nCheckpoint keys: {list(checkpoint.keys())}")
    
    # Configuration
    if "config" in checkpoint:
        cfg = checkpoint["config"]
        print(f"\nCONFIGURATION:")
        print(f"  d_model: {cfg.get('d_model')} (target: 384)")
        print(f"  n_layers: {cfg.get('n_layers')} (target: 16)")
        print(f"  n_heads: {cfg.get('n_heads')} (target: 12)")
        print(f"  d_ff: {cfg.get('d_ff')} (target: 1536)")
        print(f"  vocab_size: {cfg.get('vocab_size')} (target: 8000)")
        print(f"  max_len: {cfg.get('max_len')} (target: 512)")
    
    # Parameter count
    if "model_state_dict" in checkpoint:
        state_dict = checkpoint["model_state_dict"]
        param_count = sum(p.numel() for p in state_dict.values())
        print(f"\nPARAMETER COUNT:")
        print(f"  Actual: {param_count:,}")
        print(f"  Expected (registry): 20,347,712")
        print(f"  Target (34.54M): 34,543,424")
        print(f"  Diff from expected: {param_count - 20347712:,}")
        print(f"  Diff from target: {param_count - 34543424:,}")
    
    # Training history
    if "training" in checkpoint:
        training = checkpoint["training"]
        print(f"\nTRAINING HISTORY:")
        print(f"  Core ID: {training.get('core')}")
        print(f"  Dataset: {checkpoint.get('dataset')}")
        print(f"  Global step: {checkpoint.get('global_step')}")
        if "history" in training:
            for entry in training["history"]:
                print(f"    Epoch {entry.get('epoch')}: Step {entry.get('step')}, Val Loss: {entry.get('val_loss')}")
    
    # Layer-wise analysis
    if "model_state_dict" in checkpoint:
        state_dict = checkpoint["model_state_dict"]
        print(f"\nLAYER ANALYSIS:")
        layer_keys = [k for k in state_dict.keys() if "transformer_blocks" in k]
        unique_layers = set()
        for k in layer_keys:
            if "transformer_blocks." in k:
                parts = k.split(".")
                if len(parts) > 2:
                    unique_layers.add(parts[2])
        print(f"  Transformer layers found: {len(unique_layers)}")
        print(f"  Layer IDs: {sorted(unique_layers)}")
    
    # Tokenizer compatibility check
    print(f"\nTOKENIZER COMPATIBILITY:")
    print(f"  Vocab size from config: {cfg.get('vocab_size')}")
    print(f"  Expected tokenizer: sp_bpe_8k.model (8000 vocab)")
    print(f"  Compatibility: {'PASS' if cfg.get('vocab_size') == 8000 else 'FAIL'}")
    
    # Architecture comparison with 34.54M target
    print(f"\nARCHITECTURE COMPARISON:")
    print(f"  Parameter  | Core-02 | 34.54M Target | Match")
    print(f"  -----------|---------|---------------|------")
    print(f"  d_model    | {cfg.get('d_model'):7} | {384:13} | {'YES' if cfg.get('d_model') == 384 else 'NO'}")
    print(f"  n_layers   | {cfg.get('n_layers'):7} | {16:13} | {'YES' if cfg.get('n_layers') == 16 else 'NO'}")
    print(f"  n_heads    | {cfg.get('n_heads'):7} | {12:13} | {'YES' if cfg.get('n_heads') == 12 else 'NO'}")
    print(f"  d_ff       | {cfg.get('d_ff'):7} | {1536:13} | {'YES' if cfg.get('d_ff') == 1536 else 'NO'}")
    print(f"  vocab_size | {cfg.get('vocab_size'):7} | {8000:13} | {'YES' if cfg.get('vocab_size') == 8000 else 'NO'}")
    
    print(f"\nVERDICT:")
    print(f"  d_model match: {cfg.get('d_model') == 384}")
    print(f"  n_layers match: {cfg.get('n_layers') == 16}")
    print(f"  Overall architecture match: {cfg.get('d_model') == 384 and cfg.get('n_layers') == 16}")
    
    if cfg.get('d_model') == 384 and cfg.get('n_layers') == 8:
        print(f"\n  NOTE: Core-02 has 8 layers (half of target 16)")
        print(f"  This means Core-02 is a SHALLOWER but WIDER model")
        print(f"  Can be used for SFT, but will have less depth for reasoning")

if __name__ == "__main__":
    verify_core02()
