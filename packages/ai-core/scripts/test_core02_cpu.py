"""
Core-02 CPU Inference Test

Test Core-02 on CPU with Bengali, English, and Banglish prompts.
"""

import torch
import sys
from pathlib import Path

# Add paths
BASE_DIR = Path("C:/Users/Nusaiba/Desktop/Ai Breand/packages/ai-core")
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / "models"))

from core01.tokenizer_interface import create_default_tokenizer
from nexus_core import get_config, build_model, load_checkpoint_strict, chat_generate

def test_core02_cpu():
    print("="*70)
    print("CORE-02 CPU INFERENCE TEST")
    print("="*70)
    
    checkpoint_path = BASE_DIR / "models/checkpoints_core02_sft_v2/checkpoint_final.pt"
    
    # Load config
    config = get_config("core02")
    print(f"\nConfiguration:")
    print(f"  d_model: {config.d_model}")
    print(f"  n_layers: {config.n_layers}")
    print(f"  n_heads: {config.n_heads}")
    print(f"  vocab_size: {config.vocab_size}")
    
    # Build model
    print(f"\nBuilding model...")
    model, config = build_model("core02", config=config, device="cpu")
    
    # Load checkpoint
    print(f"Loading checkpoint: {checkpoint_path}")
    load_checkpoint_strict(model, checkpoint_path, map_location="cpu")
    model.eval()
    
    # Load tokenizer
    print(f"Loading tokenizer...")
    tokenizer = create_default_tokenizer(config)
    
    # Test prompts
    test_prompts = [
        ("English", "What is the capital of Bangladesh?"),
        ("Banglish", "Tumi kemon acho?")
    ]
    
    print(f"\n--- INFERENCE TESTS ---")
    for lang, prompt in test_prompts:
        print(f"\n[{lang}]")
        try:
            with torch.no_grad():
                response = chat_generate(
                    model, tokenizer, prompt,
                    max_new_tokens=50,
                    temperature=0.3,
                    top_k=20,
                    device="cpu"
                )
            print(f"Response: {response[:200]}...")
        except Exception as e:
            print(f"Error: {e}")
    
    print(f"\n--- CPU INFERENCE TEST COMPLETE ---")

if __name__ == "__main__":
    test_core02_cpu()
