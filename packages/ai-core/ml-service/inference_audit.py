#!/usr/bin/env python3
"""
NexusAI Inference Pipeline Audit
Test actual generation from each model
"""
import os
import sys
import io
import json

# Set UTF-8 output for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (AI_CORE, os.path.join(AI_CORE, "models")):
    if p not in sys.path:
        sys.path.insert(0, p)

from model_registry import registry

def test_model_generation(model_id, prompts):
    """Test generation from a specific model"""
    print(f"\n{'='*80}")
    print(f"Testing: {model_id}")
    print(f"{'='*80}")
    
    try:
        # Validate
        ok, why = registry.validate(model_id)
        if not ok:
            print(f"Validation failed: {why}")
            return
        
        print(f"Validation: OK")
        
        # Load
        eng = registry.load(model_id)
        print(f"Loaded: {eng['kind']}")
        
        # Test prompts
        for prompt in prompts:
            print(f"\nPrompt: '{prompt}'")
            try:
                txt, prov = registry.generate(
                    model_id,
                    prompt,
                    max_new_tokens=64,
                    temperature=0.7,
                    do_sample=True
                )
                print(f"Output: '{txt}'")
                print(f"Length: {len(txt)} chars")
                print(f"Model used: {prov.get('model_id')}")
                print(f"Generation status: {prov.get('generation_status')}")
            except Exception as e:
                print(f"Error: {e}")
    
    except Exception as e:
        print(f"Failed: {e}")

def main():
    print("=" * 80)
    print("NEXUSAI INFERENCE PIPELINE AUDIT")
    print("=" * 80)
    
    # Test prompts
    prompts = [
        "Hello",
        "What is the capital of Bangladesh?",
        "Explain how a neural network works.",
        "তুমি কেমন আছ?",
        "বাংলাদেশের রাজধানী কী?",
        "Neural network kivabe kaj kore?",
        "Tumi ki Bangla bujhte paro?"
    ]
    
    # Test each model
    models_to_test = [
        "nexus-core-01",
        "nexus-core-02",
        "nexus-core-03",
        "nexus-core-04",
        "nexus-medium"
    ]
    
    for model_id in models_to_test:
        test_model_generation(model_id, prompts[:3])  # Test first 3 prompts only for speed

if __name__ == "__main__":
    main()
