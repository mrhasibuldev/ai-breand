"""
NexusAI CPU Compatibility Test Suite

Tests CPU compatibility for model loading, inference, and checkpoint portability.
Required by NEXUSAI_PERMANENT_ENGINEERING_POLICY.md
"""

import torch
import sys
import os
from typing import Dict, Any

# Add ai-core to path
ai_core_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ai_core_dir)

print("=== NEXUSAI CPU COMPATIBILITY TEST SUITE ===")
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"Device count: {torch.cuda.device_count() if torch.cuda.is_available() else 0}")
print()

# Test 1: CPU Device Selection
print("[TEST 1] CPU Device Selection")
try:
    device = torch.device("cpu")
    tensor = torch.randn(10, 10).to(device)
    print(f"[PASS] CPU device works: {tensor.device}")
except Exception as e:
    print(f"[FAIL] CPU device selection: {e}")

# Test 2: Model Loading on CPU
print("\n[TEST 2] Model Loading on CPU")
try:
    sys.path.insert(0, os.path.join(ai_core_dir, "core01"))
    from core01 import NexusAICore01
    from nexusai_core_01.config.model_config import NexusAICore01Config
    
    config = NexusAICore01Config()
    model = NexusAICore01(config).to("cpu")
    # Check device by checking first parameter
    device = next(model.parameters()).device
    print(f"[PASS] Model loaded on CPU: {device}")
except Exception as e:
    print(f"[FAIL] Model loading on CPU: {e}")

# Test 3: Checkpoint Loading on CPU
print("\n[TEST 3] Checkpoint Loading on CPU")
try:
    checkpoint_path = "../models/checkpoints_core01_run3/checkpoint_final.pt"
    if os.path.exists(checkpoint_path):
        checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
        print(f"[PASS] Checkpoint loaded on CPU")
        print(f"  Checkpoint keys: {list(checkpoint.keys())}")
    else:
        print(f"[SKIP] Checkpoint not found: {checkpoint_path}")
except Exception as e:
    print(f"[FAIL] Checkpoint loading on CPU: {e}")

# Test 4: Tokenizer on CPU
print("\n[TEST 4] Tokenizer on CPU")
try:
    from core01.tokenizer_interface import NexusAITokenizer
    tokenizer_path = os.path.join(ai_core_dir, "data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model")
    if os.path.exists(tokenizer_path):
        tokenizer = NexusAITokenizer(tokenizer_path, config)
        test_text = "What is your name?"
        tokens = tokenizer.encode(test_text)
        decoded = tokenizer.decode(tokens)
        print(f"[PASS] Tokenizer works on CPU")
        print(f"  Text: {test_text}")
        print(f"  Tokens: {len(tokens)}")
        print(f"  Decoded: {decoded}")
    else:
        print(f"[SKIP] Tokenizer not found: {tokenizer_path}")
except Exception as e:
    print(f"[FAIL] Tokenizer on CPU: {e}")

# Test 5: Inference on CPU
print("\n[TEST 5] Inference on CPU")
try:
    input_ids = torch.randint(0, config.vocab_size, (1, 10)).to("cpu")
    with torch.no_grad():
        logits = model(input_ids)
    print(f"[PASS] Inference works on CPU")
    print(f"  Logits shape: {logits.shape}")
except Exception as e:
    print(f"[FAIL] Inference on CPU: {e}")

# Test 6: Device-Aware Checkpoint Loading
print("\n[TEST 6] Device-Aware Checkpoint Loading")
try:
    if os.path.exists(checkpoint_path):
        # Load on CPU explicitly
        checkpoint_cpu = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
        print(f"[PASS] Device-aware checkpoint loading (CPU)")
        
        # Try to load state dict
        if "model_state_dict" in checkpoint_cpu:
            model.load_state_dict(checkpoint_cpu["model_state_dict"])
            print(f"[PASS] State dict loaded on CPU")
    else:
        print(f"[SKIP] Checkpoint not found")
except Exception as e:
    print(f"[FAIL] Device-aware checkpoint loading: {e}")

print("\n=== CPU COMPATIBILITY TEST COMPLETE ===")
