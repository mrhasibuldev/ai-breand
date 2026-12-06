"""
Core-01 CPU Inference Test

Test Core-01 (8.97M) to verify conversational capability.
"""

import torch
import sys
from pathlib import Path

# Add paths
BASE_DIR = Path("C:/Users/Nusaiba/Desktop/Ai Breand/packages/ai-core")
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / "models"))

from nexusai_core_01.config.model_config import NexusAICore01Config
from core01.inference import create_inference_engine

def test_core01_cpu():
    print("="*70)
    print("CORE-01 CPU INFERENCE TEST")
    print("="*70)
    
    checkpoint_path = BASE_DIR / "models/checkpoints_core01_run3/checkpoint_final.pt"
    
    # Load config
    config = NexusAICore01Config()
    print(f"\nConfiguration:")
    print(f"  d_model: {config.d_model}")
    print(f"  n_layers: {config.n_layers}")
    print(f"  n_heads: {config.n_heads}")
    print(f"  vocab_size: {config.vocab_size}")
    
    # Create inference engine
    print(f"\nCreating inference engine...")
    engine = create_inference_engine(config, checkpoint_path, device="cpu")
    
    # Test prompts
    test_prompts = [
        "What is the capital of Bangladesh?",
        "Tumi kemon acho?",
        "How are you today?"
    ]
    
    print(f"\n--- INFERENCE TESTS ---")
    for prompt in test_prompts:
        print(f"\nPrompt: {prompt}")
        try:
            with torch.no_grad():
                response = engine.generate(
                    prompt,
                    max_new_tokens=50,
                    temperature=0.8,
                    top_k=50
                )
            text = response.get("generated_text", "")
            print(f"Response: {text[:200]}...")
        except Exception as e:
            print(f"Error: {e}")
    
    print(f"\n--- CPU INFERENCE TEST COMPLETE ---")

if __name__ == "__main__":
    test_core01_cpu()
