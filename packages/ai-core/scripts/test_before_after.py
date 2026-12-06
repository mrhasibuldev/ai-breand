"""
Test Trained Model - Before/After Comparison
"""

import torch
import sys
from pathlib import Path

BASE_DIR = Path("C:/Users/Nusaiba/Desktop/Ai Breand/packages/ai-core")
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / "models"))

from nexusai_core_01.config.model_config import NexusAICore01Config
from core01.transformer import NexusAICore01
from core01.tokenizer_interface import NexusAITokenizer
from core01.inference import create_inference_engine

def test_model_comparison():
    print("="*70)
    print("BEFORE/AFTER SFT COMPARISON")
    print("="*70)
    
    config = NexusAICore01Config()
    tokenizer_path = BASE_DIR / "data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model"
    
    original_checkpoint = BASE_DIR / "models/checkpoints_core01_run3/checkpoint_final.pt"
    trained_checkpoint = BASE_DIR / "models/checkpoints_core01_sft_quick/checkpoint_final.pt"
    
    test_prompts = [
        "What is the capital of Bangladesh?",
        "Tumi kemon acho?",
        "How are you today?"
    ]
    
    print("\n--- ORIGINAL MODEL (PRE-SFT) ---")
    engine_original = create_inference_engine(config, original_checkpoint, device="cpu")
    
    for prompt in test_prompts:
        print(f"\nPrompt: {prompt}")
        with torch.no_grad():
            response = engine_original.generate(prompt, max_new_tokens=30, temperature=0.8, top_k=50)
        text = response.get("generated_text", "")
        print(f"Response: {text[:100]}...")
    
    print("\n--- TRAINED MODEL (POST-SFT) ---")
    
    # Load trained model
    model = NexusAICore01(config)
    checkpoint = torch.load(trained_checkpoint, map_location="cpu", weights_only=False)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    
    tokenizer = NexusAITokenizer(str(tokenizer_path), config)
    
    for prompt in test_prompts:
        print(f"\nPrompt: {prompt}")
        tokens = tokenizer.encode(prompt)
        input_ids = torch.tensor([tokens], dtype=torch.long)
        
        with torch.no_grad():
            output = model(input_ids)
            logits = output[0, -1]  # Get next token logits
            next_token = torch.argmax(logits).item()
            generated = tokenizer.decode([next_token])
        
        print(f"Response: {generated}...")
    
    print("\n" + "="*70)
    print("COMPARISON COMPLETE")
    print("="*70)

if __name__ == "__main__":
    test_model_comparison()
