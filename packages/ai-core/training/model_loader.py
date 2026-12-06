#!/usr/bin/env python3
"""
NexusAI Model Loader

Loads NexusAI model architectures with specific configs.
"""
import torch
import torch.nn as nn
import sys
import os
from typing import Dict, Any

# Add training bundle to path
ai_core_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
training_bundle_dir = os.path.join(ai_core_dir, "training_bundle", "NexusAI_Complete_Training_Bundle_V3")
if training_bundle_dir not in sys.path:
    sys.path.insert(0, training_bundle_dir)

from training_bundle.NexusAI_Complete_Training_Bundle_V3.training.transformer import NexusAICore01
from training_bundle.NexusAI_Complete_Training_Bundle_V3.models.nexusai_core_01.config.model_config import NexusAICore01Config

# Add model configs to path
models_dir = os.path.join(ai_core_dir, "models")
if models_dir not in sys.path:
    sys.path.insert(0, models_dir)


def load_nexusai_model(config: Dict[str, Any]) -> NexusAICore01:
    """
    Load NexusAI model with given configuration.

    Args:
        config: Configuration dictionary (from NexusAICore0XConfig.to_dict())

    Returns:
        NexusAICore01 model instance
    """
    # Create a config object compatible with NexusAICore01
    # The training bundle uses NexusAICore01Config, but we can adapt

    class AdapterConfig:
        """Adapter to make Core-02/03/04 configs compatible with NexusAICore01"""
        def __init__(self, config_dict: Dict[str, Any]):
            self.vocab_size = config_dict.get("vocab_size", 8000)
            self.d_model = config_dict.get("d_model", 256)
            self.n_layers = config_dict.get("n_layers", 6)
            self.n_heads = config_dict.get("n_heads", 8)
            self.d_ff = config_dict.get("d_ff", 1024)
            self.max_len = config_dict.get("max_len", 512)
            self.dropout = config_dict.get("dropout", 0.1)
            self.positional_encoding = config_dict.get("positional_encoding", "sinusoidal")
            self.pad_id = config_dict.get("pad_id", 0)
            self.unk_id = config_dict.get("unk_id", 1)
            self.bos_id = config_dict.get("bos_id", 2)
            self.eos_id = config_dict.get("eos_id", 3)
            self.weight_init_std = config_dict.get("weight_init_std", 0.02)

            # Model identity
            self.model_name = config_dict.get("model_name", "nexusai-core-01")
            self.model_version = config_dict.get("model_version", "0.1.0")
            self.model_status = config_dict.get("model_status", "UNTRAINED")

            # Inference config
            self.max_new_tokens = config_dict.get("max_new_tokens", 100)
            self.temperature = config_dict.get("temperature", 0.8)
            self.top_k = config_dict.get("top_k", 50)
            self.top_p = config_dict.get("top_p", 0.9)
            self.repetition_penalty = config_dict.get("repetition_penalty", 1.2)

    adapter_config = AdapterConfig(config)
    model = NexusAICore01(adapter_config)

    return model, adapter_config


def load_core03_model():
    """Load Core-03 model with its config"""
    from nexusai_core_03.config.model_config import NexusAICore03Config
    config = NexusAICore03Config()
    return load_nexusai_model(config.to_dict())


def load_core02_model():
    """Load Core-02 model with its config"""
    from nexusai_core_02.config.model_config import NexusAICore02Config
    config = NexusAICore02Config()
    return load_nexusai_model(config.to_dict())


def load_core04_model():
    """Load Core-04 model with its config"""
    from nexusai_core_04.config.model_config import NexusAICore04Config
    config = NexusAICore04Config()
    return load_nexusai_model(config.to_dict())
