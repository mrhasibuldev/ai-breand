#!/usr/bin/env python3
"""
Safe Training Engine Adapter for NexusAI SFT Training

Integrates SafeTrainingEngine with the existing NexusAI training infrastructure.
"""
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torch.optim import AdamW
from torch.optim.lr_scheduler import LambdaLR
import os
import sys
from typing import Optional, Dict, Any
from datetime import datetime

# Add training bundle to path
ai_core_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
training_bundle_dir = os.path.join(ai_core_dir, "training_bundle", "NexusAI_Complete_Training_Bundle_V3")
if training_bundle_dir not in sys.path:
    sys.path.insert(0, training_bundle_dir)

from training.transformer import NexusAICore01
from training.tokenizer_interface import NexusAITokenizer

# Import SafeTrainingEngine
import safe_training_engine
SafeTrainingEngine = safe_training_engine.SafeTrainingEngine
OOMError = safe_training_engine.OOMError
NaNError = safe_training_engine.NaNError
CheckpointIncompatibleError = safe_training_engine.CheckpointIncompatibleError


class SFTTrainingAdapter:
    """
    Adapter to use SafeTrainingEngine with NexusAI SFT training.

    This wraps the existing NexusAI model architecture with SafeTrainingEngine's
    OOM/NaN protection and checkpoint resume capabilities.
    """

    def __init__(
        self,
        model: nn.Module,
        config: Dict[str, Any],
        tokenizer_path: str,
        output_dir: str,
        device: str = "cpu",
        run_id: Optional[str] = None,
        tokenizer_config: Optional[Any] = None
    ):
        """
        Initialize the SFT training adapter.

        Args:
            model: NexusAI model instance
            config: Training configuration dictionary
            tokenizer_path: Path to tokenizer
            output_dir: Output directory for checkpoints
            device: Device to train on
            run_id: Unique run identifier
            tokenizer_config: Tokenizer configuration object
        """
        self.model = model
        self.config = config
        self.tokenizer_path = tokenizer_path
        self.output_dir = output_dir
        self.device = device

        # Create run ID if not provided
        if run_id is None:
            run_id = f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.run_id = run_id

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # Load tokenizer for hashing
        if tokenizer_config is None:
            # Create a compatible config from config dict
            class TokenizerConfig:
                def __init__(self, config_dict):
                    self.vocab_size = config_dict.get("vocab_size", 8000)
                    self.pad_id = config_dict.get("pad_id", 0)
                    self.unk_id = config_dict.get("unk_id", 1)
                    self.bos_id = config_dict.get("bos_id", 2)
                    self.eos_id = config_dict.get("eos_id", 3)
            tokenizer_config = TokenizerConfig(config)

        self.tokenizer = NexusAITokenizer(tokenizer_path, tokenizer_config)

        # Initialize SafeTrainingEngine
        self.engine = SafeTrainingEngine(
            model=model,
            tokenizer=self.tokenizer,
            config=config,
            output_dir=output_dir,
            device=device
        )
        self.engine.run_id = run_id  # Override generated run_id

        # Setup optimizer and scheduler
        self.engine.setup_optimizer()

    def train_epoch(
        self,
        train_loader: DataLoader,
        val_loader: Optional[DataLoader] = None,
        checkpoint_interval: int = 500
    ) -> Dict[str, Any]:
        """
        Train for one epoch with SafeTrainingEngine.

        Args:
            train_loader: Training data loader
            val_loader: Validation data loader (optional)
            checkpoint_interval: Checkpoint saving interval (in steps)

        Returns:
            Training metrics dictionary
        """
        self.model.train()
        total_loss = 0.0
        num_batches = 0

        for batch_idx, batch in enumerate(train_loader):
            try:
                # SafeTrainingEngine expects "labels", dataset provides "targets"
                # Convert for compatibility
                batch_compat = {
                    "input_ids": batch["input_ids"],
                    "labels": batch["targets"]
                }
                loss = self.engine.train_step(batch_compat)
                total_loss += loss
                num_batches += 1

                # Validation at interval
                if val_loader and self.engine.global_step % checkpoint_interval == 0:
                    val_loss = self.validate(val_loader)
                    print(f"Step {self.engine.global_step}: Train Loss = {loss:.4f}, Val Loss = {val_loss:.4f}")

                    # Save checkpoint
                    checkpoint_path = self.engine.save_checkpoint()
                    print(f"Checkpoint saved: {checkpoint_path}")
                else:
                    if batch_idx % 10 == 0:
                        print(f"Step {self.engine.global_step}: Loss = {loss:.4f}")

            except OOMError as e:
                print(f"OOM Error: {e}")
                # SafeTrainingEngine preserves last good checkpoint
                raise
            except NaNError as e:
                print(f"NaN Error: {e}")
                raise
            except Exception as e:
                print(f"Training error at step {self.engine.global_step}: {e}")
                raise

        avg_loss = total_loss / num_batches if num_batches > 0 else 0.0

        return {
            "avg_loss": avg_loss,
            "global_step": self.engine.global_step,
            "current_epoch": self.engine.current_epoch
        }

    def validate(self, val_loader: DataLoader) -> float:
        """
        Validate model.

        Args:
            val_loader: Validation data loader

        Returns:
            Average validation loss
        """
        self.model.eval()
        total_loss = 0.0
        num_batches = 0

        with torch.no_grad():
            for batch in val_loader:
                input_ids = batch["input_ids"].to(self.device)
                targets = batch["targets"].to(self.device)

                # Model expects "targets" (not "labels")
                loss = self.model(input_ids, targets)
                total_loss += loss.item()
                num_batches += 1

        return total_loss / num_batches if num_batches > 0 else 0.0

    def save_checkpoint(self) -> str:
        """Save checkpoint using SafeTrainingEngine"""
        return self.engine.save_checkpoint()

    def load_checkpoint(self, checkpoint_path: str) -> None:
        """Load checkpoint using SafeTrainingEngine"""
        self.engine.load_checkpoint(checkpoint_path)

    def get_training_state(self) -> Dict[str, Any]:
        """Get current training state"""
        return {
            "global_step": self.engine.global_step,
            "current_epoch": self.engine.current_epoch,
            "best_val_loss": self.engine.best_val_loss,
            "run_id": self.engine.run_id
        }
