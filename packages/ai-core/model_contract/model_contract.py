"""
NexusAI Permanent Model Contract

Defines the stable interface for all NexusAI models so future compatible checkpoints
can be exchanged without changing application code.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum


class ModelStatus(Enum):
    """Model status"""
    OPERATIONAL = "operational"
    TRAINING_READY = "training_ready"
    ARCHITECTURE_READY = "architecture_ready"
    DISABLED = "disabled"
    INCOMPATIBLE = "incompatible"
    FAILED = "failed"


class ArchitectureFamily(Enum):
    """Supported architecture families"""
    CORE01_DECODER_ONLY = "core01_decoder_only"
    CORE_DECODER_ONLY_SFT = "core_decoder_only_sft"
    MEDIUM_TRANSFORMER = "medium_transformer"
    VISION_TRANSFORMER = "vision_transformer"
    LATENT_DIFFUSION = "latent_diffusion"
    VIDEO_DIFFUSION = "video_diffusion"
    SPEECH_TRANSFORMER = "speech_transformer"
    POINT_CLOUD_TRANSFORMER = "point_cloud_transformer"
    TRANSFORMER_CONTROL = "transformer_control"


@dataclass
class ModelCapability:
    """Model capability definition"""
    capability_id: str
    name: str
    description: str
    category: str  # language, reasoning, coding, math, creative, etc.


@dataclass
class ModelManifest:
    """
    Permanent model manifest
    
    This is the stable contract for all NexusAI models.
    Future compatible checkpoints must satisfy this contract.
    """
    # Stable identifiers
    model_id: str
    model_name: str
    version: str
    
    # Role and scope
    role: str  # general, language, reasoning, coding, math, creative, etc.
    scope: str
    responsibilities: List[str]
    
    # Architecture
    architecture_family: ArchitectureFamily
    architecture_config: Dict[str, Any]
    parameter_count: int
    
    # Tokenizer
    tokenizer_id: str
    tokenizer_version: str
    vocab_size: int
    special_tokens: Dict[str, int]  # bos, eos, pad, unk
    
    # I/O contract
    max_context_length: int
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]
    
    # Generation configuration
    generation_config: Dict[str, Any]
    
    # Capabilities
    supported_languages: List[str]
    supported_tasks: List[str]
    capabilities: List[ModelCapability]
    
    # Checkpoint
    checkpoint_path: Optional[str]
    checkpoint_sha256: Optional[str]
    checkpoint_version: Optional[str]
    
    # Compatibility
    compatibility_requirements: Dict[str, Any]
    
    # Resources
    resource_requirements: Dict[str, Any]
    
    # Status
    status: ModelStatus
    evaluation_results: Optional[Dict[str, Any]]
    
    # Metadata
    created_at: str
    updated_at: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class ModelContractValidator:
    """
    Validates that a checkpoint satisfies the model contract.
    """
    
    def __init__(self):
        pass
    
    def validate_checkpoint(self, manifest: ModelManifest, checkpoint_path: str) -> Dict[str, Any]:
        """
        Validate a checkpoint against the model manifest.
        
        Returns:
            Validation result with 'valid' boolean and 'errors' list
        """
        errors = []
        warnings = []
        
        # Check checkpoint exists
        import os
        if not os.path.exists(checkpoint_path):
            errors.append(f"Checkpoint not found: {checkpoint_path}")
            return {"valid": False, "errors": errors, "warnings": warnings}
        
        # Check SHA-256
        import hashlib
        actual_sha256 = self._sha256_file(checkpoint_path)
        if manifest.checkpoint_sha256 and actual_sha256 != manifest.checkpoint_sha256:
            errors.append(f"SHA-256 mismatch: expected {manifest.checkpoint_sha256}, got {actual_sha256}")
        
        # Check parameter count
        import torch
        try:
            checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
            if "model_state_dict" in checkpoint:
                state_dict = checkpoint["model_state_dict"]
                actual_params = sum(p.numel() for p in state_dict.values())
                if actual_params != manifest.parameter_count:
                    warnings.append(f"Parameter count mismatch: expected {manifest.parameter_count}, got {actual_params}")
        except Exception as e:
            errors.append(f"Failed to load checkpoint: {e}")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "actual_sha256": actual_sha256
        }
    
    def _sha256_file(self, path: str) -> str:
        import hashlib
        h = hashlib.sha256()
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(1 << 20), b''):
                h.update(chunk)
        return h.hexdigest()


class ModelFactory:
    """
    Factory for loading models based on their manifest.
    """
    
    def __init__(self):
        self.loaded_models = {}
    
    def load_model(self, manifest: ModelManifest, device: str = "cpu") -> Dict[str, Any]:
        """
        Load a model based on its manifest.
        
        Returns:
            Model engine with metadata
        """
        # This would integrate with the existing model_registry
        # For now, return a placeholder
        return {
            "model_id": manifest.model_id,
            "engine": "placeholder",
            "device": device,
            "load_time": 0.0
        }
    
    def unload_model(self, model_id: str) -> bool:
        """
        Unload a model to free resources.
        """
        if model_id in self.loaded_models:
            del self.loaded_models[model_id]
            return True
        return False


class ModelRegistry:
    """
    Central registry for all NexusAI models with permanent contracts.
    """
    
    def __init__(self):
        self.manifests: Dict[str, ModelManifest] = {}
        self.validator = ModelContractValidator()
        self.factory = ModelFactory()
    
    def register_model(self, manifest: ModelManifest) -> bool:
        """
        Register a model with its permanent contract.
        """
        self.manifests[manifest.model_id] = manifest
        return True
    
    def get_manifest(self, model_id: str) -> Optional[ModelManifest]:
        """
        Get a model's permanent contract.
        """
        return self.manifests.get(model_id)
    
    def validate_and_load(self, model_id: str, device: str = "cpu") -> Dict[str, Any]:
        """
        Validate and load a model in one atomic operation.
        """
        manifest = self.get_manifest(model_id)
        if not manifest:
            return {"valid": False, "errors": ["Model not registered"]}
        
        if not manifest.checkpoint_path:
            return {"valid": False, "errors": ["No checkpoint path in manifest"]}
        
        validation = self.validator.validate_checkpoint(manifest, manifest.checkpoint_path)
        
        if not validation["valid"]:
            return validation
        
        # Load the model
        engine = self.factory.load_model(manifest, device)
        
        return {
            "valid": True,
            "errors": [],
            "warnings": validation["warnings"],
            "engine": engine
        }
