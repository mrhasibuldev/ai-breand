"""
Forensic Analysis Script for Core-01 Empty Generation

Investigates why Core-01 loads successfully but generates empty output.
"""

import os
import sys
import torch
import json
import time

# Add paths
service_dir = os.path.dirname(os.path.abspath(__file__))
ai_core_dir = os.path.dirname(service_dir)
sys.path.insert(0, ai_core_dir)

from model_registry import registry, MODEL_DEFS

def analyze_core01_generation():
    """Detailed forensic analysis of Core-01 generation"""
    
    print("=" * 80)
    print("CORE-01 EMPTY GENERATION FORENSIC ANALYSIS")
    print("=" * 80)
    
    model_id = "nexus-core-01"
    model_def = MODEL_DEFS[model_id]
    
    print(f"\nModel ID: {model_id}")
    print(f"Name: {model_def['name']}")
    print(f"Architecture: {model_def['architecture']}")
    print(f"Checkpoint: {model_def['checkpoint']}")
    print(f"Expected Params: {model_def['expected_params']}")
    print(f"Config: {model_def['config']}")
    
    # Step 1: Check checkpoint exists
    print("\n--- Step 1: Checkpoint Integrity ---")
    checkpoint_path = model_def['checkpoint']
    if os.path.exists(checkpoint_path):
        print(f"[OK] Checkpoint exists: {checkpoint_path}")
        file_size = os.path.getsize(checkpoint_path) / (1024 * 1024)
        print(f"  File size: {file_size:.2f} MB")
    else:
        print(f"[FAIL] Checkpoint missing: {checkpoint_path}")
        return False
    
    # Step 2: Load checkpoint
    print("\n--- Step 2: Load Checkpoint ---")
    try:
        checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
        print(f"[OK] Checkpoint loaded successfully")
        
        if "model_state_dict" in checkpoint:
            state_dict = checkpoint["model_state_dict"]
            print(f"  Keys in state_dict: {len(state_dict)}")
            print(f"  Sample keys: {list(state_dict.keys())[:5]}")
            
            # Count parameters
            total_params = sum(p.numel() for p in state_dict.values())
            print(f"  Total parameters: {total_params:,}")
            print(f"  Expected: {model_def['expected_params']:,}")
            print(f"  Match: {total_params == model_def['expected_params']}")
        else:
            print(f"  Warning: No 'model_state_dict' key found")
            print(f"  Available keys: {list(checkpoint.keys())}")
    except Exception as e:
        print(f"[FAIL] Failed to load checkpoint: {e}")
        return False
    
    # Step 3: Load via registry
    print("\n--- Step 3: Load via Registry ---")
    try:
        engine = registry.load(model_id, device="cpu")
        print(f"[OK] Registry load successful")
        print(f"  Engine type: {type(engine)}")
        
        if hasattr(engine, 'model'):
            model = engine.model
            print(f"  Model type: {type(model)}")
            print(f"  Model device: {next(model.parameters()).device}")
            print(f"  Model eval mode: {not model.training}")
    except Exception as e:
        print(f"[FAIL] Registry load failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Step 4: Tokenizer check
    print("\n--- Step 4: Tokenizer Check ---")
    tokenizer_path = model_def['tokenizer']
    if os.path.exists(tokenizer_path):
        print(f"[OK] Tokenizer exists: {tokenizer_path}")
        
        try:
            import sentencepiece as spm
            sp = spm.SentencePieceProcessor()
            sp.load(tokenizer_path)
            print(f"  Vocab size: {sp.get_piece_size()}")
            print(f"  Expected vocab: {model_def['vocab_size']}")
            
            # Test tokenization
            test_text = "Hello, how are you?"
            tokens = sp.encode(test_text, out_type=int)
            print(f"  Test text: '{test_text}'")
            print(f"  Token count: {len(tokens)}")
            print(f"  Tokens: {tokens[:10]}")
            
            # Check special tokens
            print(f"  BOS ID: {sp.bos_id()}")
            print(f"  EOS ID: {sp.eos_id()}")
            print(f"  PAD ID: {sp.pad_id()}")
            print(f"  UNK ID: {sp.unk_id()}")
        except Exception as e:
            print(f"[FAIL] Tokenizer test failed: {e}")
    else:
        print(f"[FAIL] Tokenizer missing: {tokenizer_path}")
        return False
    
    # Step 5: Test generation with detailed logging
    print("\n--- Step 5: Test Generation ---")
    try:
        test_prompt = "Hello, how are you?"
        print(f"  Prompt: '{test_prompt}'")
        
        # Generate via registry
        result = registry.generate(model_id, test_prompt, max_new_tokens=20)
        print(f"  Result type: {type(result)}")
        print(f"  Result: {result}")
        
        if isinstance(result, tuple):
            output = result[0]
        elif isinstance(result, dict):
            output = result.get("generated_text", "")
        else:
            output = str(result)
        
        print(f"  Output: '{output}'")
        print(f"  Output length: {len(output)}")
        print(f"  Empty: {len(output.strip()) == 0}")
        
        if len(output.strip()) == 0:
            print("\n[WARNING] GENERATION ISSUE: Empty output detected")
            print("Possible causes:")
            print("  1. Model undertrained (pretraining only, no SFT)")
            print("  2. Generation configuration issue (max_tokens, temperature, etc.)")
            print("  3. EOS token generated immediately")
            print("  4. Attention mask issue")
            print("  5. Numerical instability in logits")
        else:
            print("\n[OK] Generation produced output")
    except Exception as e:
        print(f"[FAIL] Generation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "=" * 80)
    print("FORENSIC ANALYSIS COMPLETE")
    print("=" * 80)
    return True

if __name__ == "__main__":
    analyze_core01_generation()
