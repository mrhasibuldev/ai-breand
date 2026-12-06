"""
NexusAI 34.54M Checkpoint Local Verification Script

Verifies the recovered 34.54M checkpoint from Google Drive.
Target Checkpoint:
  models/checkpoints_core01_34m/checkpoint_maxsteps_34M.pt
  SHA256: 80fd3655165246fbd86d333845dce97f9f7722d1300976143f91ef66353178da
  Expected params: 34,543,424
  Architecture: d_model=384, n_layers=16, n_heads=12, d_ff=1536
"""

import os
import sys
import torch
import time
import hashlib
import json
from datetime import datetime

# Fix Windows encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Add paths
ai_core_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ai_core_dir)
sys.path.insert(0, os.path.join(ai_core_dir, "models"))
sys.path.insert(0, os.path.join(ai_core_dir, "ml-service"))

# Import model components
from nexusai_core_01.config.model_config import NexusAICore01Config
from core01.transformer import NexusAICore01
from core01.tokenizer_interface import create_default_tokenizer

# Constants
CHECKPOINT_PATH = os.path.join(ai_core_dir, "models/checkpoints_core01_34m/checkpoint_maxsteps_34M.pt")
EXPECTED_SHA256 = "80fd3655165246fbd86d333845dce97f9f7722d1300976143f91ef66353178da"
EXPECTED_CONFIG = {
    'd_model': 384,
    'n_layers': 16,
    'n_heads': 12,
    'd_ff': 1536,
    'vocab_size': 8000,
    'max_len': 512
}
EXPECTED_PARAMS = 34543424

def sha256_file(path, chunk=1<<20):
    """Calculate SHA256 of a file."""
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for c in iter(lambda: f.read(chunk), b''):
            h.update(c)
    return h.hexdigest()

def main():
    print("="*70)
    print("NEXUSAI 34.54M CHECKPOINT LOCAL VERIFICATION")
    print("="*70)
    print(f"Timestamp: {datetime.now().isoformat()}")
    print(f"Device: CPU")
    print(f"PyTorch version: {torch.__version__}")
    print(f"Checkpoint path: {CHECKPOINT_PATH}")
    
    # Step 1: Verify checkpoint exists and SHA256
    print("\n" + "="*70)
    print("STEP 1: VERIFY CHECKPOINT EXISTENCE AND SHA256")
    print("="*70)
    
    if not os.path.exists(CHECKPOINT_PATH):
        print(f"❌ Checkpoint not found: {CHECKPOINT_PATH}")
        print(f"\nACTION REQUIRED:")
        print(f"1. Run Colab notebook: colab/Drive_Checkpoint_Recovery_Corrected.ipynb")
        print(f"2. Download checkpoint_maxsteps_34M.pt from Colab")
        print(f"3. Place in: models/checkpoints_core01_34m/")
        return
    
    file_size = os.path.getsize(CHECKPOINT_PATH) / (1024 * 1024)
    print(f"✓ File exists: {CHECKPOINT_PATH}")
    print(f"✓ File size: {file_size:.2f} MB")
    
    actual_sha256 = sha256_file(CHECKPOINT_PATH)
    print(f"✓ SHA256: {actual_sha256}")
    
    if actual_sha256 == EXPECTED_SHA256:
        print(f"✓ SHA256 matches expected")
    else:
        print(f"❌ SHA256 MISMATCH!")
        print(f"  Expected: {EXPECTED_SHA256}")
        print(f"  Actual:   {actual_sha256}")
        return
    
    # Step 2: Load checkpoint and inspect metadata
    print("\n" + "="*70)
    print("STEP 2: LOAD CHECKPOINT AND INSPECT METADATA")
    print("="*70)
    
    checkpoint = torch.load(CHECKPOINT_PATH, map_location='cpu', weights_only=False)
    
    print(f"Checkpoint keys: {list(checkpoint.keys())}")
    
    metadata = {
        'step': checkpoint.get('step', 'N/A'),
        'epoch': checkpoint.get('epoch', 'N/A'),
        'train_loss': checkpoint.get('train_loss', 'N/A'),
        'val_loss': checkpoint.get('val_loss', 'N/A'),
        'model_status': checkpoint.get('model_status', 'N/A'),
        'timestamp': checkpoint.get('timestamp', 'N/A')
    }
    
    print("\nCheckpoint Metadata:")
    for key, value in metadata.items():
        print(f"  {key}: {value}")
    
    # Step 3: Load model with 34.54M architecture
    print("\n" + "="*70)
    print("STEP 3: LOAD MODEL WITH 34.54M ARCHITECTURE")
    print("="*70)
    
    config = NexusAICore01Config()
    config.d_model = EXPECTED_CONFIG['d_model']
    config.n_layers = EXPECTED_CONFIG['n_layers']
    config.n_heads = EXPECTED_CONFIG['n_heads']
    config.d_ff = EXPECTED_CONFIG['d_ff']
    config.vocab_size = EXPECTED_CONFIG['vocab_size']
    config.max_len = EXPECTED_CONFIG['max_len']
    
    print(f"Configuration:")
    print(f"  d_model: {config.d_model}")
    print(f"  n_layers: {config.n_layers}")
    print(f"  n_heads: {config.n_heads}")
    print(f"  d_ff: {config.d_ff}")
    print(f"  vocab_size: {config.vocab_size}")
    print(f"  max_len: {config.max_len}")
    print(f"  Expected params: {config.estimated_parameter_count():,}")
    
    model = NexusAICore01(config)
    print(f"✓ Model built")
    print(f"  Actual params: {model.count_parameters():,}")
    
    # Load checkpoint
    state_dict = checkpoint.get('model_state_dict', checkpoint)
    
    has_core01_keys = any(k.startswith('transformer_blocks.') for k in state_dict.keys())
    print(f"  Core-01 style keys: {has_core01_keys}")
    
    missing, unexpected = model.load_state_dict(state_dict, strict=True)
    
    if missing:
        print(f"❌ Missing keys: {len(missing)}")
        for k in missing[:5]:
            print(f"    {k}")
    
    if unexpected:
        print(f"❌ Unexpected keys: {len(unexpected)}")
        for k in unexpected[:5]:
            print(f"    {k}")
    
    if not missing and not unexpected:
        print(f"✓ Strict load successful")
    
    model.eval()
    print(f"✓ Model set to eval mode")
    
    # Step 4: Check NaN/Inf in weights
    print("\n" + "="*70)
    print("STEP 4: CHECK NAN/INF IN WEIGHTS")
    print("="*70)
    
    nan_count = 0
    inf_count = 0
    total_tensors = 0
    
    for name, param in model.named_parameters():
        total_tensors += 1
        if torch.isnan(param).any():
            nan_count += 1
            print(f"❌ NaN in {name}")
        if torch.isinf(param).any():
            inf_count += 1
            print(f"❌ Inf in {name}")
    
    print(f"Total tensors: {total_tensors}")
    print(f"NaN count: {nan_count}")
    print(f"Inf count: {inf_count}")
    
    if nan_count == 0 and inf_count == 0:
        print(f"✓ All weights finite")
    else:
        print(f"❌ Weight integrity check failed")
        return
    
    # Step 5: Load tokenizer
    print("\n" + "="*70)
    print("STEP 5: LOAD TOKENIZER")
    print("="*70)
    
    try:
        tokenizer = create_default_tokenizer(config)
        print(f"✓ Tokenizer loaded")
        print(f"  Vocab size: {tokenizer.get_vocab_size()}")
        print(f"  BOS ID: {tokenizer.bos_id}")
        print(f"  EOS ID: {tokenizer.eos_id}")
        print(f"  PAD ID: {tokenizer.pad_id}")
    except Exception as e:
        print(f"❌ Tokenizer loading failed: {e}")
        return
    
    # Step 6: Forward pass tests
    print("\n" + "="*70)
    print("STEP 6: FORWARD PASS TESTS")
    print("="*70)
    
    test_inputs = [
        ("bengali", "তোমার নাম কী?"),
        ("english", "What is artificial intelligence?"),
        ("banglish", "Tumi ki Bangla bujhte paro?"),
        ("mixed", "আমি NexusAI তৈরি করছি. What is a neural network?"),
    ]
    
    forward_results = []
    
    for lang, text in test_inputs:
        print(f"\n--- {lang.upper()}: {text[:50]}... ---")
        
        try:
            tokens = tokenizer.encode(text, add_special_tokens=True)
            input_ids = torch.tensor([tokens], dtype=torch.long)
            
            print(f"  Tokens: {len(tokens)}")
            print(f"  Input shape: {input_ids.shape}")
            
            with torch.no_grad():
                start = time.time()
                logits = model(input_ids)
                elapsed = (time.time() - start) * 1000
            
            print(f"  Output shape: {logits.shape}")
            print(f"  Latency: {elapsed:.1f} ms")
            
            if torch.isnan(logits).any():
                print(f"  ❌ NaN in output")
                forward_results.append({"lang": lang, "status": "FAIL", "reason": "NaN in output"})
            elif torch.isinf(logits).any():
                print(f"  ❌ Inf in output")
                forward_results.append({"lang": lang, "status": "FAIL", "reason": "Inf in output"})
            else:
                print(f"  ✓ Forward pass successful")
                forward_results.append({"lang": lang, "status": "PASS", "latency_ms": elapsed})
                
        except Exception as e:
            print(f"  ❌ Error: {e}")
            forward_results.append({"lang": lang, "status": "FAIL", "reason": str(e)})
    
    # Step 7: Text generation tests
    print("\n" + "="*70)
    print("STEP 7: TEXT GENERATION TESTS")
    print("="*70)
    
    generation_tests = [
        ("bengali", "তোমার নাম কী?"),
        ("bengali", "বাংলাদেশের রাজধানীর নাম কী?"),
        ("english", "What is your name?"),
        ("banglish", "Tumi ki korte paro?"),
        ("mixed", "আমি NexusAI তৈরি করছি. What is a neural network?"),
    ]
    
    generation_results = []
    max_new_tokens = 32
    
    for lang, prompt in generation_tests:
        print(f"\n--- {lang.upper()}: {prompt[:50]}... ---")
        
        try:
            start = time.time()
            
            tokens = tokenizer.encode(prompt, add_special_tokens=True)
            generated_ids = tokens.copy()
            
            for i in range(max_new_tokens):
                if len(generated_ids) >= config.max_len:
                    break
                
                current_ids = torch.tensor([generated_ids], dtype=torch.long)
                with torch.no_grad():
                    logits = model(current_ids)
                    next_token = torch.argmax(logits[0, -1, :]).item()
                
                generated_ids.append(next_token)
                
                if next_token == tokenizer.eos_id:
                    break
            
            elapsed = (time.time() - start) * 1000
            
            generated_text = tokenizer.decode(generated_ids, skip_special_tokens=True)
            new_tokens = generated_ids[len(tokens):]
            
            print(f"  Prompt tokens: {len(tokens)}")
            print(f"  Generated tokens: {len(new_tokens)}")
            print(f"  Latency: {elapsed:.1f} ms")
            print(f"  Tokens/sec: {len(new_tokens) / (elapsed/1000):.1f}")
            print(f"  Output: {generated_text[:100]}...")
            
            if not generated_text.strip() or generated_text.strip() == prompt.strip():
                print(f"  ⚠ Empty or repetitive output")
                generation_results.append({
                    "lang": lang, "status": "WEAK",
                    "output": generated_text, "tokens": len(new_tokens),
                    "latency_ms": elapsed
                })
            else:
                print(f"  ✓ Generation successful")
                generation_results.append({
                    "lang": lang, "status": "SUCCESS",
                    "output": generated_text, "tokens": len(new_tokens),
                    "latency_ms": elapsed
                })
                
        except Exception as e:
            print(f"  ❌ Error: {e}")
            generation_results.append({
                "lang": lang, "status": "FAIL",
                "reason": str(e)
            })
    
    # Step 8: Save report
    print("\n" + "="*70)
    print("STEP 8: SAVE VERIFICATION REPORT")
    print("="*70)
    
    forward_passes = sum(1 for r in forward_results if r['status'] == 'PASS')
    forward_total = len(forward_results)
    
    gen_success = sum(1 for r in generation_results if r['status'] == 'SUCCESS')
    gen_total = len(generation_results)
    
    report = {
        "timestamp": datetime.now().isoformat(),
        "checkpoint_path": CHECKPOINT_PATH,
        "sha256": actual_sha256,
        "sha256_match": actual_sha256 == EXPECTED_SHA256,
        "metadata": metadata,
        "config": EXPECTED_CONFIG,
        "expected_params": EXPECTED_PARAMS,
        "actual_params": model.count_parameters(),
        "params_match": model.count_parameters() == EXPECTED_PARAMS,
        "weight_integrity": {
            "nan_count": nan_count,
            "inf_count": inf_count,
            "pass": nan_count == 0 and inf_count == 0
        },
        "forward_pass_results": forward_results,
        "forward_pass_summary": {"passed": forward_passes, "total": forward_total},
        "generation_results": generation_results,
        "generation_summary": {"successful": gen_success, "total": gen_total},
        "creator": "Hasibul only"
    }
    
    report_path = os.path.join(ai_core_dir, "logs", f"verify_34m_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Report saved to: {report_path}")
    
    print("\n" + "="*70)
    print("VERIFICATION SUMMARY")
    print("="*70)
    print(f"SHA256 match: {actual_sha256 == EXPECTED_SHA256}")
    print(f"Parameter match: {model.count_parameters() == EXPECTED_PARAMS}")
    print(f"Weight integrity: {nan_count} NaN, {inf_count} Inf")
    print(f"Forward pass: {forward_passes}/{forward_total} passed")
    print(f"Generation: {gen_success}/{gen_total} successful")
    print("\n" + "="*70)
    print("VERIFICATION COMPLETE")
    print("="*70)

if __name__ == "__main__":
    main()
