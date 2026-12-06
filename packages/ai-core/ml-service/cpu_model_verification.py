"""
NexusAI CPU Model Verification Script

Tests the actual NexusAI neural model on CPU without CUDA.
Verifies checkpoint loading, forward pass, and text generation.

Target Checkpoint (Google Drive):
  /content/drive/MyDrive/NexusAI/Training/nexusai_24M_correct_20261126_1738/checkpoint_maxsteps.pt
  SHA256: 80fd3655165246fbd86d333845dce97f9f7722d1300976143f91ef66353178da
  Expected params: 34,543,424

Local Fallback (Core-01):
  packages/ai-core/models/checkpoints_core01_run3/checkpoint_final.pt
  Expected params: 8,973,632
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

def sha256_file(path, chunk=1<<20):
    """Calculate SHA256 of a file."""
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for c in iter(lambda: f.read(chunk), b''):
            h.update(c)
    return h.hexdigest()

def verify_checkpoint(checkpoint_path, expected_sha256=None):
    """Verify checkpoint exists and matches SHA256."""
    print("="*70)
    print("CHECKPOINT VERIFICATION")
    print("="*70)
    
    if not os.path.exists(checkpoint_path):
        print(f"❌ Checkpoint not found: {checkpoint_path}")
        return False, None
    
    file_size = os.path.getsize(checkpoint_path) / (1024 * 1024)
    print(f"✓ File exists: {checkpoint_path}")
    print(f"✓ File size: {file_size:.2f} MB")
    
    actual_sha256 = sha256_file(checkpoint_path)
    print(f"✓ SHA256: {actual_sha256}")
    
    if expected_sha256:
        if actual_sha256 == expected_sha256:
            print(f"✓ SHA256 matches expected")
        else:
            print(f"❌ SHA256 mismatch!")
            print(f"  Expected: {expected_sha256}")
            print(f"  Actual:   {actual_sha256}")
            return False, None
    
    return True, actual_sha256

def load_model_and_checkpoint(checkpoint_path, expected_config):
    """Load model with specific config and checkpoint."""
    print("\n" + "="*70)
    print("MODEL LOADING")
    print("="*70)
    
    # Create config
    config = NexusAICore01Config()
    config.d_model = expected_config['d_model']
    config.n_layers = expected_config['n_layers']
    config.n_heads = expected_config['n_heads']
    config.d_ff = expected_config['d_ff']
    config.vocab_size = expected_config['vocab_size']
    config.max_len = expected_config['max_len']
    
    print(f"Configuration:")
    print(f"  d_model: {config.d_model}")
    print(f"  n_layers: {config.n_layers}")
    print(f"  n_heads: {config.n_heads}")
    print(f"  d_ff: {config.d_ff}")
    print(f"  vocab_size: {config.vocab_size}")
    print(f"  max_len: {config.max_len}")
    print(f"  Expected params: {config.estimated_parameter_count():,}")
    
    # Build model
    model = NexusAICore01(config)
    print(f"✓ Model built")
    print(f"  Actual params: {model.count_parameters():,}")
    
    # Load checkpoint
    print(f"\nLoading checkpoint: {checkpoint_path}")
    checkpoint = torch.load(checkpoint_path, map_location='cpu', weights_only=False)
    
    # Get state dict
    state_dict = checkpoint.get('model_state_dict', checkpoint)
    
    # Check for Core-01 style keys
    has_core01_keys = any(k.startswith('transformer_blocks.') for k in state_dict.keys())
    print(f"  Core-01 style keys: {has_core01_keys}")
    
    # Load with strict check
    missing, unexpected = model.load_state_dict(state_dict, strict=True)
    
    if missing:
        print(f"❌ Missing keys: {len(missing)}")
        for k in missing[:5]:
            print(f"    {k}")
        if len(missing) > 5:
            print(f"    ... and {len(missing) - 5} more")
    
    if unexpected:
        print(f"❌ Unexpected keys: {len(unexpected)}")
        for k in unexpected[:5]:
            print(f"    {k}")
        if len(unexpected) > 5:
            print(f"    ... and {len(unexpected) - 5} more")
    
    if not missing and not unexpected:
        print(f"✓ Strict load successful")
    
    model.eval()
    print(f"✓ Model set to eval mode")
    
    return model, config, checkpoint

def check_nan_inf(model):
    """Check for NaN/Inf in model weights."""
    print("\n" + "="*70)
    print("WEIGHT INTEGRITY CHECK")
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
        return True
    else:
        print(f"❌ Weight integrity check failed")
        return False

def test_forward_pass(model, tokenizer, test_inputs):
    """Test forward pass with various inputs."""
    print("\n" + "="*70)
    print("FORWARD PASS TESTS")
    print("="*70)
    
    results = []
    
    for lang, text in test_inputs:
        print(f"\n--- {lang.upper()}: {text[:50]}... ---")
        
        try:
            # Encode
            tokens = tokenizer.encode(text, add_special_tokens=True)
            input_ids = torch.tensor([tokens], dtype=torch.long)
            
            print(f"  Tokens: {len(tokens)}")
            print(f"  Input shape: {input_ids.shape}")
            
            # Forward pass
            with torch.no_grad():
                start = time.time()
                logits = model(input_ids)
                elapsed = (time.time() - start) * 1000
                
            print(f"  Output shape: {logits.shape}")
            print(f"  Latency: {elapsed:.1f} ms")
            
            # Check for NaN/Inf
            if torch.isnan(logits).any():
                print(f"  ❌ NaN in output")
                results.append({"lang": lang, "text": text, "status": "FAIL", "reason": "NaN in output"})
            elif torch.isinf(logits).any():
                print(f"  ❌ Inf in output")
                results.append({"lang": lang, "text": text, "status": "FAIL", "reason": "Inf in output"})
            else:
                print(f"  ✓ Forward pass successful")
                results.append({"lang": lang, "text": text, "status": "PASS", "latency_ms": elapsed})
                
        except Exception as e:
            print(f"  ❌ Error: {e}")
            results.append({"lang": lang, "text": text, "status": "FAIL", "reason": str(e)})
    
    return results

def test_text_generation(model, tokenizer, config, test_prompts, max_new_tokens=32):
    """Test autoregressive text generation."""
    print("\n" + "="*70)
    print("TEXT GENERATION TESTS")
    print("="*70)
    
    results = []
    
    for lang, prompt in test_prompts:
        print(f"\n--- {lang.upper()}: {prompt[:50]}... ---")
        
        try:
            start = time.time()
            
            # Simple greedy generation
            tokens = tokenizer.encode(prompt, add_special_tokens=True)
            input_ids = torch.tensor([tokens], dtype=torch.long)
            
            generated_ids = tokens.copy()
            
            for i in range(max_new_tokens):
                if len(generated_ids) >= config.max_len:
                    break
                
                current_ids = torch.tensor([generated_ids], dtype=torch.long)
                with torch.no_grad():
                    logits = model(current_ids)
                    next_token = torch.argmax(logits[0, -1, :]).item()
                
                generated_ids.append(next_token)
                
                # Stop at EOS
                if next_token == tokenizer.eos_id:
                    break
            
            elapsed = (time.time() - start) * 1000
            
            # Decode
            generated_text = tokenizer.decode(generated_ids, skip_special_tokens=True)
            new_tokens = generated_ids[len(tokens):]
            
            print(f"  Prompt tokens: {len(tokens)}")
            print(f"  Generated tokens: {len(new_tokens)}")
            print(f"  Latency: {elapsed:.1f} ms")
            print(f"  Tokens/sec: {len(new_tokens) / (elapsed/1000):.1f}")
            print(f"  Output: {generated_text[:100]}...")
            
            if not generated_text.strip() or generated_text.strip() == prompt.strip():
                print(f"  ⚠ Empty or repetitive output")
                results.append({
                    "lang": lang, "prompt": prompt, "status": "WEAK",
                    "output": generated_text, "tokens": len(new_tokens),
                    "latency_ms": elapsed, "reason": "empty_or_repetitive"
                })
            else:
                print(f"  ✓ Generation successful")
                results.append({
                    "lang": lang, "prompt": prompt, "status": "SUCCESS",
                    "output": generated_text, "tokens": len(new_tokens),
                    "latency_ms": elapsed
                })
                
        except Exception as e:
            print(f"  ❌ Error: {e}")
            results.append({
                "lang": lang, "prompt": prompt, "status": "FAIL",
                "reason": str(e)
            })
    
    return results

def main():
    """Main verification routine."""
    print("="*70)
    print("NEXUSAI CPU MODEL VERIFICATION")
    print("="*70)
    print(f"Timestamp: {datetime.now().isoformat()}")
    print(f"Device: CPU")
    print(f"PyTorch version: {torch.__version__}")
    
    # Test inputs
    forward_pass_tests = [
        ("bengali", "তোমার নাম কী?"),
        ("english", "What is artificial intelligence?"),
        ("banglish", "Tumi ki Bangla bujhte paro?"),
        ("mixed", "আমি NexusAI তৈরি করছি. What is a neural network?"),
    ]
    
    generation_tests = [
        ("bengali", "তোমার নাম কী?"),
        ("bengali", "বাংলাদেশের রাজধানীর নাম কী?"),
        ("english", "What is your name?"),
        ("banglish", "Tumi ki korte paro?"),
        ("mixed", "আমি NexusAI তৈরি করছি. What is a neural network?"),
    ]
    
    # Checkpoint paths
    google_drive_checkpoint = "/content/drive/MyDrive/NexusAI/Training/nexusai_24M_correct_20261126_1738/checkpoint_maxsteps.pt"
    google_drive_sha256 = "80fd3655165246fbd86d333845dce97f9f7722d1300976143f91ef66353178da"
    
    local_fallback = os.path.join(ai_core_dir, "models/checkpoints_core01_run3/checkpoint_final.pt")
    
    # Try Google Drive checkpoint first (Colab only)
    if os.path.exists(google_drive_checkpoint):
        print("\n✓ Google Drive checkpoint found - using 34.54M model")
        checkpoint_path = google_drive_checkpoint
        expected_config = {
            'd_model': 384, 'n_layers': 16, 'n_heads': 12,
            'd_ff': 1536, 'vocab_size': 8000, 'max_len': 512
        }
        expected_sha256 = google_drive_sha256
    elif os.path.exists(local_fallback):
        print("\n⚠ Google Drive checkpoint not found - using local Core-01 fallback")
        checkpoint_path = local_fallback
        expected_config = {
            'd_model': 256, 'n_layers': 6, 'n_heads': 8,
            'd_ff': 1024, 'vocab_size': 8000, 'max_len': 512
        }
        expected_sha256 = None
    else:
        print(f"\n❌ No checkpoint found!")
        print(f"  Google Drive: {google_drive_checkpoint}")
        print(f"  Local fallback: {local_fallback}")
        return
    
    # Verify checkpoint
    valid, sha256 = verify_checkpoint(checkpoint_path, expected_sha256)
    if not valid:
        print("\n❌ Checkpoint verification failed")
        return
    
    # Load model
    try:
        model, config, checkpoint = load_model_and_checkpoint(checkpoint_path, expected_config)
    except Exception as e:
        print(f"\n❌ Model loading failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Check weights
    weights_ok = check_nan_inf(model)
    if not weights_ok:
        print("\n❌ Weight integrity check failed")
        return
    
    # Load tokenizer
    print("\n" + "="*70)
    print("TOKENIZER LOADING")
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
    
    # Test forward pass
    forward_results = test_forward_pass(model, tokenizer, forward_pass_tests)
    
    # Test generation
    generation_results = test_text_generation(model, tokenizer, config, generation_tests)
    
    # Summary
    print("\n" + "="*70)
    print("VERIFICATION SUMMARY")
    print("="*70)
    
    forward_passes = sum(1 for r in forward_results if r['status'] == 'PASS')
    forward_total = len(forward_results)
    print(f"Forward pass: {forward_passes}/{forward_total} passed")
    
    gen_success = sum(1 for r in generation_results if r['status'] == 'SUCCESS')
    gen_total = len(generation_results)
    print(f"Generation: {gen_success}/{gen_total} successful")
    
    # Save report
    report = {
        "timestamp": datetime.now().isoformat(),
        "checkpoint_path": checkpoint_path,
        "checkpoint_sha256": sha256,
        "config": {
            "d_model": config.d_model,
            "n_layers": config.n_layers,
            "n_heads": config.n_heads,
            "d_ff": config.d_ff,
            "vocab_size": config.vocab_size,
            "max_len": config.max_len,
            "parameters": model.count_parameters()
        },
        "weight_integrity": weights_ok,
        "forward_pass_results": forward_results,
        "generation_results": generation_results,
        "forward_pass_summary": {"passed": forward_passes, "total": forward_total},
        "generation_summary": {"successful": gen_success, "total": gen_total}
    }
    
    report_path = os.path.join(ai_core_dir, "logs", f"cpu_verification_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Report saved to: {report_path}")
    print("\n" + "="*70)
    print("VERIFICATION COMPLETE")
    print("="*70)

if __name__ == "__main__":
    main()
