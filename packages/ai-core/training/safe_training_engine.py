"""
Safe Training Engine with OOM/NaN Protection and Full Checkpoint Resume
For NexusAI Core-02, Core-03, Core-04
"""
import torch
import torch.nn as nn
import numpy as np
import random
import json
import hashlib
import shutil
import os
from pathlib import Path
from typing import Dict, Optional, Any, Tuple
from datetime import datetime
import traceback


class TrainingError(Exception):
    """Base class for training errors"""
    pass


class OOMError(TrainingError):
    """Out of memory error"""
    pass


class NaNError(TrainingError):
    """NaN loss or gradient detected"""
    pass


class CheckpointIncompatibleError(TrainingError):
    """Checkpoint incompatible with current configuration"""
    pass


class SafeTrainingEngine:
    """
    Safe training engine with:
    - OOM/NaN protection
    - Full checkpoint resume
    - Compatibility validation
    - Atomic checkpoint writes
    """

    def __init__(
        self,
        model: nn.Module,
        tokenizer,
        config: Dict[str, Any],
        output_dir: str,
        device: str = "cuda"
    ):
        self.model = model.to(device)
        self.tokenizer = tokenizer
        self.config = config
        self.output_dir = Path(output_dir)
        self.device = device
        self.run_id = self._generate_run_id()

        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Training state
        self.global_step = 0
        self.current_epoch = 0
        self.optimizer = None
        self.scheduler = None
        self.scaler = None  # For AMP

        # Best checkpoint tracking
        self.best_val_loss = float('inf')
        self.best_checkpoint_path = None

        # Compute hashes for compatibility validation
        self.tokenizer_hash = self._compute_tokenizer_hash()
        self.config_hash = self._compute_config_hash()

    def _generate_run_id(self) -> str:
        """Generate unique run ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"run_{timestamp}"

    def _compute_tokenizer_hash(self) -> str:
        """Compute tokenizer hash for compatibility validation"""
        # Hash vocab size and special tokens
        pad_id = self.tokenizer.pad_id if callable(self.tokenizer.pad_id) else self.tokenizer.pad_id
        eos_id = self.tokenizer.eos_id if callable(self.tokenizer.eos_id) else self.tokenizer.eos_id
        data = f"{self.tokenizer.get_vocab_size()}_{pad_id}_{eos_id}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]

    def _compute_config_hash(self) -> str:
        """Compute config hash for compatibility validation"""
        data = json.dumps(self.config, sort_keys=True)
        return hashlib.sha256(data.encode()).hexdigest()[:16]

    def setup_optimizer(self):
        """Setup optimizer and scheduler"""
        self.optimizer = torch.optim.AdamW(
            self.model.parameters(),
            lr=self.config.get('learning_rate', 3e-5),
            weight_decay=self.config.get('weight_decay', 0.01)
        )

        # Use constant scheduler (no warmup) to avoid LambdaLR boolean tensor issues
        # Warmup can be added later if needed with a different implementation
        self.scheduler = torch.optim.lr_scheduler.ConstantLR(
            self.optimizer,
            factor=1.0
        )

        # AMP scaler if enabled
        if self.config.get('use_amp', False) and self.device == 'cuda':
            self.scaler = torch.cuda.amp.GradScaler()

    def _check_nan_loss(self, loss: torch.Tensor) -> None:
        """Check for NaN or infinite loss"""
        if torch.isnan(loss).any() or torch.isinf(loss).any():
            raise NaNError(f"Invalid loss detected: {loss.item()}")

    def _check_nan_gradients(self) -> None:
        """Check for NaN or infinite gradients"""
        for name, param in self.model.named_parameters():
            if param.grad is not None:
                if not torch.isfinite(param.grad).all():
                    raise NaNError(f"Invalid gradient in parameter: {name}")

    def _get_rng_states(self) -> Dict[str, Any]:
        """Get all RNG states for resume"""
        return {
            'python': random.getstate(),
            'numpy': np.random.get_state(),
            'torch_cpu': torch.get_rng_state(),
            'torch_cuda': torch.cuda.get_rng_state_all() if torch.cuda.is_available() else None
        }

    def _set_rng_states(self, states: Dict[str, Any]) -> None:
        """Restore all RNG states"""
        random.setstate(states['python'])
        np.random.set_state(states['numpy'])
        torch.set_rng_state(states['torch_cpu'])
        if states['torch_cuda'] is not None and torch.cuda.is_available():
            torch.cuda.set_rng_state_all(states['torch_cuda'])

    def save_checkpoint(self, is_best: bool = False) -> str:
        """
        Save checkpoint atomically
        Returns: path to saved checkpoint
        """
        checkpoint_path = self.output_dir / f"checkpoint_step_{self.global_step}.pt"
        temp_path = checkpoint_path.with_suffix('.tmp')

        checkpoint = {
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'scheduler_state_dict': self.scheduler.state_dict() if self.scheduler else None,
            'scaler_state_dict': self.scaler.state_dict() if self.scaler else None,
            'global_step': self.global_step,
            'current_epoch': self.current_epoch,
            'best_val_loss': self.best_val_loss,
            'rng_states': self._get_rng_states(),
            'tokenizer_hash': self.tokenizer_hash,
            'config_hash': self.config_hash,
            'config': self.config,
            'run_id': self.run_id,
            'timestamp': datetime.now().isoformat()
        }

        # Atomic write: write to temp file, then rename
        torch.save(checkpoint, temp_path)
        shutil.move(str(temp_path), str(checkpoint_path))

        # Save as best if needed
        if is_best:
            best_path = self.output_dir / "checkpoint_best.pt"
            temp_best = best_path.with_suffix('.tmp')
            shutil.copy(str(checkpoint_path), str(temp_best))
            shutil.move(str(temp_best), str(best_path))
            self.best_checkpoint_path = best_path

        # Save latest (copy on Windows, symlink on Unix)
        latest_path = self.output_dir / "checkpoint_latest.pt"
        if latest_path.exists():
            latest_path.unlink()
        if os.name == 'nt':  # Windows
            shutil.copy(str(checkpoint_path), str(latest_path))
        else:
            latest_path.symlink_to(checkpoint_path.name)

        return str(checkpoint_path)

    def load_checkpoint(self, checkpoint_path: str) -> Dict[str, Any]:
        """
        Load checkpoint with compatibility validation
        Returns: metadata from checkpoint
        """
        checkpoint_path = Path(checkpoint_path)

        if not checkpoint_path.exists():
            raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")

        # Load checkpoint (handle PyTorch 2.6 weights_only default)
        try:
            checkpoint = torch.load(checkpoint_path, map_location=self.device, weights_only=False)
        except:
            # Fallback for older PyTorch versions
            checkpoint = torch.load(checkpoint_path, map_location=self.device)

        # Validate compatibility
        if checkpoint['tokenizer_hash'] != self.tokenizer_hash:
            raise CheckpointIncompatibleError(
                f"Tokenizer hash mismatch: {checkpoint['tokenizer_hash']} vs {self.tokenizer_hash}"
            )

        if checkpoint['config_hash'] != self.config_hash:
            print("WARNING: Config hash mismatch. Configuration may have changed.")
            print("This could lead to unexpected behavior.")

        # Restore states
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
        
        if checkpoint['scheduler_state_dict'] and self.scheduler:
            self.scheduler.load_state_dict(checkpoint['scheduler_state_dict'])

        if checkpoint['scaler_state_dict'] and self.scaler:
            self.scaler.load_state_dict(checkpoint['scaler_state_dict'])

        self.global_step = checkpoint['global_step']
        self.current_epoch = checkpoint['current_epoch']
        self.best_val_loss = checkpoint['best_val_loss']
        self.run_id = checkpoint.get('run_id', self.run_id)

        # Restore RNG states
        self._set_rng_states(checkpoint['rng_states'])

        print(f"Resumed from step {self.global_step}, epoch {self.current_epoch}")

        return checkpoint

    def train_step(self, batch: Dict[str, torch.Tensor]) -> float:
        """
        Single training step with OOM/NaN protection
        Returns: loss value
        """
        input_ids = batch['input_ids'].to(self.device)
        # Support both "labels" and "targets" for compatibility
        targets = batch.get('labels', batch.get('targets')).to(self.device)

        self.optimizer.zero_grad()

        try:
            if self.scaler:
                # AMP training
                with torch.cuda.amp.autocast():
                    loss = self.model(input_ids, targets=targets)
                    self._check_nan_loss(loss)

                self.scaler.scale(loss).backward()
                self._check_nan_gradients()
                self.scaler.unscale_(self.optimizer)
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), self.config.get('max_grad_norm', 1.0))
                self.scaler.step(self.optimizer)
                self.scaler.update()
            else:
                # Regular training
                loss = self.model(input_ids, targets=targets)
                self._check_nan_loss(loss)

                loss.backward()
                self._check_nan_gradients()
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), self.config.get('max_grad_norm', 1.0))
                self.optimizer.step()

        except RuntimeError as e:
            if 'out of memory' in str(e).lower():
                # Clean up CUDA memory
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
                raise OOMError(f"OOM at step {self.global_step}: {e}")
            else:
                raise

        if self.scheduler is not None:
            self.scheduler.step()
        self.global_step += 1

        return loss.item()

    def validate_step(self, batch: Dict[str, torch.Tensor]) -> float:
        """
        Single validation step
        Returns: loss value
        """
        input_ids = batch['input_ids'].to(self.device)
        labels = batch['labels'].to(self.device)

        with torch.no_grad():
            loss = self.model(input_ids, labels=labels)
            self._check_nan_loss(loss)

        return loss.item()

    def train_epoch(self, train_loader, step_counter: int = 0) -> float:
        """
        Train for one epoch with error handling
        Returns: average loss
        """
        self.model.train()
        total_loss = 0.0
        num_batches = 0

        for batch in train_loader:
            try:
                loss = self.train_step(batch)
                total_loss += loss
                num_batches += 1

                # Checkpoint saving
                if self.global_step % self.config.get('save_every', 500) == 0:
                    self.save_checkpoint()

                # Validation
                if self.global_step % self.config.get('validation_every', 100) == 0:
                    print(f"Step {self.global_step}, Loss: {loss:.4f}")

            except OOMError as e:
                print(f"ERROR: {e}")
                print("Preserving last known-good checkpoint")
                raise
            except NaNError as e:
                print(f"ERROR: {e}")
                print("Preserving last known-good checkpoint")
                raise
            except Exception as e:
                print(f"ERROR at step {self.global_step}: {e}")
                traceback.print_exc()
                raise

        return total_loss / num_batches if num_batches > 0 else 0.0

    def validate_epoch(self, val_loader) -> float:
        """
        Validate for one epoch
        Returns: average loss
        """
        self.model.eval()
        total_loss = 0.0
        num_batches = 0

        for batch in val_loader:
            try:
                loss = self.validate_step(batch)
                total_loss += loss
                num_batches += 1
            except Exception as e:
                print(f"Validation error: {e}")
                continue

        return total_loss / num_batches if num_batches > 0 else 0.0

    def save_training_summary(self, metrics: Dict[str, Any]):
        """Save training summary"""
        summary = {
            'run_id': self.run_id,
            'config': self.config,
            'final_global_step': self.global_step,
            'final_epoch': self.current_epoch,
            'best_val_loss': self.best_val_loss,
            'metrics': metrics,
            'tokenizer_hash': self.tokenizer_hash,
            'config_hash': self.config_hash,
            'timestamp': datetime.now().isoformat()
        }

        summary_path = self.output_dir / "training_summary.json"
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)

        print(f"Training summary saved to: {summary_path}")
