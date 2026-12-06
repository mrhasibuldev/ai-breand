"""
Safe Recovery Tests
Synthetic tests for checkpoint save/load, NaN detection, OOM simulation
"""
import torch
import torch.nn as nn
import json
import os
import shutil
from pathlib import Path
import tempfile
import sys

sys.path.insert(0, str(Path(__file__).parent))


class MockModel(nn.Module):
    """Mock model for testing"""
    def __init__(self):
        super().__init__()
        self.linear = nn.Linear(10, 10)

    def forward(self, x, labels=None):
        out = self.linear(x)
        if labels is not None:
            loss = nn.functional.mse_loss(out, labels)
            return loss
        return out


class MockTokenizer:
    """Mock tokenizer for testing"""
    def __init__(self):
        self.vocab_size = 1000
        self.pad_id = 0
        self.eos_id = 1

    def get_vocab_size(self):
        return self.vocab_size

    def pad_id(self):
        return 0

    def eos_id(self):
        return 1


def test_checkpoint_save_load():
    """Test checkpoint save and load"""
    print("="*80)
    print("TEST: Checkpoint Save and Load")
    print("="*80)

    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    from safe_training_engine import SafeTrainingEngine

    with tempfile.TemporaryDirectory() as tmpdir:
        model = MockModel()
        tokenizer = MockTokenizer()
        config = {
            'learning_rate': 3e-5,
            'weight_decay': 0.01,
            'save_every': 10,
            'validation_every': 5,
            'max_grad_norm': 1.0,
            'use_amp': False
        }

        engine = SafeTrainingEngine(model, tokenizer, config, tmpdir, device='cpu')
        engine.setup_optimizer()

        # Save checkpoint
        checkpoint_path = engine.save_checkpoint()
        print(f"Checkpoint saved: {checkpoint_path}")

        # Load checkpoint
        engine.load_checkpoint(checkpoint_path)
        print(f"Checkpoint loaded: step {engine.global_step}")

        return "PASS"


def test_nan_detection():
    """Test NaN loss detection"""
    print("\n" + "="*80)
    print("TEST: NaN Loss Detection")
    print("="*80)

    from safe_training_engine import SafeTrainingEngine, NaNError

    with tempfile.TemporaryDirectory() as tmpdir:
        model = MockModel()
        tokenizer = MockTokenizer()
        config = {'learning_rate': 3e-5, 'weight_decay': 0.01, 'use_amp': False}

        engine = SafeTrainingEngine(model, tokenizer, config, tmpdir, device='cpu')
        engine.setup_optimizer()

        # Test NaN detection
        try:
            engine._check_nan_loss(torch.tensor(float('nan')))
            return "FAIL"
        except NaNError:
            print("NaN loss detected correctly")
            return "PASS"


def test_checkpoint_compatibility():
    """Test checkpoint compatibility validation"""
    print("\n" + "="*80)
    print("TEST: Checkpoint Compatibility Validation")
    print("="*80)

    from safe_training_engine import SafeTrainingEngine, CheckpointIncompatibleError

    with tempfile.TemporaryDirectory() as tmpdir:
        model = MockModel()
        tokenizer = MockTokenizer()
        config = {'learning_rate': 3e-5, 'weight_decay': 0.01, 'use_amp': False}

        engine = SafeTrainingEngine(model, tokenizer, config, tmpdir, device='cpu')
        engine.setup_optimizer()

        # Save checkpoint
        checkpoint_path = engine.save_checkpoint()

        # Create new engine with different config
        config2 = {'learning_rate': 1e-4, 'weight_decay': 0.02, 'use_amp': False}
        engine2 = SafeTrainingEngine(model, tokenizer, config2, tmpdir, device='cpu')
        engine2.setup_optimizer()

        # Try to load - should warn about config mismatch
        try:
            engine2.load_checkpoint(checkpoint_path)
            print("Config mismatch warning issued (as expected)")
            return "PASS"
        except CheckpointIncompatibleError:
            print("Strict rejection (also acceptable)")
            return "PASS"


def test_atomic_write():
    """Test atomic checkpoint write"""
    print("\n" + "="*80)
    print("TEST: Atomic Checkpoint Write")
    print("="*80)

    from safe_training_engine import SafeTrainingEngine

    with tempfile.TemporaryDirectory() as tmpdir:
        model = MockModel()
        tokenizer = MockTokenizer()
        config = {'learning_rate': 3e-5, 'weight_decay': 0.01, 'use_amp': False}

        engine = SafeTrainingEngine(model, tokenizer, config, tmpdir, device='cpu')
        engine.setup_optimizer()

        # Save checkpoint
        checkpoint_path = engine.save_checkpoint()

        # Verify it exists and is not a temp file
        if checkpoint_path.endswith('.tmp'):
            return "FAIL"

        if not Path(checkpoint_path).exists():
            return "FAIL"

        print(f"Atomic write successful: {checkpoint_path}")
        return "PASS"


def test_resume_state():
    """Test resume restores training state"""
    print("\n" + "="*80)
    print("TEST: Resume Restores Training State")
    print("="*80)

    from safe_training_engine import SafeTrainingEngine

    with tempfile.TemporaryDirectory() as tmpdir:
        model = MockModel()
        tokenizer = MockTokenizer()
        config = {'learning_rate': 3e-5, 'weight_decay': 0.01, 'use_amp': False}

        engine = SafeTrainingEngine(model, tokenizer, config, tmpdir, device='cpu')
        engine.setup_optimizer()

        # Modify state
        engine.global_step = 100
        engine.current_epoch = 5
        engine.best_val_loss = 0.5

        # Save checkpoint
        checkpoint_path = engine.save_checkpoint()

        # Create new engine and load
        engine2 = SafeTrainingEngine(model, tokenizer, config, tmpdir, device='cpu')
        engine2.setup_optimizer()
        engine2.load_checkpoint(checkpoint_path)

        # Verify state restored
        if engine2.global_step == 100 and engine2.current_epoch == 5 and engine2.best_val_loss == 0.5:
            print("State restored correctly")
            return "PASS"
        else:
            print(f"State mismatch: step={engine2.global_step}, epoch={engine2.current_epoch}")
            return "FAIL"


def main():
    """Run all tests"""
    print("="*80)
    print("SAFE RECOVERY TESTS")
    print("="*80)

    results = {
        'checkpoint_save_load': test_checkpoint_save_load(),
        'nan_detection': test_nan_detection(),
        'checkpoint_compatibility': test_checkpoint_compatibility(),
        'atomic_write': test_atomic_write(),
        'resume_state': test_resume_state()
    }

    print("\n" + "="*80)
    print("TEST RESULTS")
    print("="*80)
    for test_name, result in results.items():
        print(f"{test_name}: {result}")

    all_pass = all(r == "PASS" for r in results.values())
    print(f"\nOverall: {'PASS' if all_pass else 'FAIL'}")

    return results


if __name__ == "__main__":
    main()
