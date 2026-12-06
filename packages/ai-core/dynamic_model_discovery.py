"""
NexusAI Dynamic Model Discovery
Integrates with existing model_registry to provide runtime discovery and validation
"""
import os
import sys
import torch
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

# Add AI core to path for registry import
AI_CORE = os.path.dirname(os.path.abspath(__file__))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

@dataclass
class ModelInfo:
    model_id: str
    checkpoint_path: str
    size_bytes: int
    sha256: str
    config: Dict
    status: str
    languages: List[str]
    capabilities: List[str]
    loader_type: str
    params: int

class DynamicModelDiscovery:
    """Discover and validate models against the existing registry structure"""

    def __init__(self, models_root: str = None):
        if models_root is None:
            models_root = os.path.join(AI_CORE, "models")
        self.models_root = Path(models_root)
        self.models: Dict[str, ModelInfo] = {}
        self.registry = None
    
    def load_registry(self):
        """Load the existing model_registry module"""
        try:
            from ai_core.ml_service.model_registry import ModelRegistry as ExistingRegistry
            self.registry = ExistingRegistry()
            print(f"Loaded existing registry with {len(self.registry._models)} models")
        except ImportError:
            try:
                # Try direct import from ml_service
                ml_service_path = os.path.join(AI_CORE, "ml-service")
                if ml_service_path not in sys.path:
                    sys.path.insert(0, ml_service_path)
                from model_registry import ModelRegistry as ExistingRegistry
                self.registry = ExistingRegistry()
                print(f"Loaded existing registry with {len(self.registry._models)} models")
            except Exception as e:
                print(f"Failed to load existing registry: {e}")
                self.registry = None
        except Exception as e:
            print(f"Failed to load existing registry: {e}")
            self.registry = None

    def discover_models(self) -> Dict[str, ModelInfo]:
        """Discover and validate models against registry definitions"""
        models = {}

        if not self.models_root.exists():
            print(f"Models root not found: {self.models_root}")
            return models

        # Load existing registry for validation
        self.load_registry()

        if self.registry:
            # Validate models from registry
            for model_id, reg_def in self.registry._models.items():
                checkpoint_path = reg_def.get("checkpoint")
                if not checkpoint_path or not os.path.exists(checkpoint_path):
                    print(f"Missing checkpoint for {model_id}: {checkpoint_path}")
                    continue

                size_bytes = os.path.getsize(checkpoint_path)
                sha256 = self._compute_sha256(checkpoint_path)

                # Try to load checkpoint to verify structure
                config, params, loader_type = self._load_checkpoint_metadata(checkpoint_path)

                models[model_id] = ModelInfo(
                    model_id=model_id,
                    checkpoint_path=checkpoint_path,
                    size_bytes=size_bytes,
                    sha256=sha256,
                    config=config,
                    status="discovered",
                    languages=reg_def.get("languages", []),
                    capabilities=self._infer_capabilities(reg_def.get("status", "")),
                    loader_type=loader_type,
                    params=params
                )
                print(f"Validated {model_id}: {size_bytes} bytes, {params} params, {loader_type}")
        else:
            # Fallback: scan all .pt files in models root
            print("Registry not available, scanning all .pt files")
            for checkpoint_file in self.models_root.rglob("*.pt"):
                if checkpoint_file.stat().st_size < 1000:  # Skip tiny files
                    continue

                model_id = checkpoint_file.stem
                size_bytes = checkpoint_file.stat().st_size
                sha256 = self._compute_sha256(checkpoint_file)

                config, params, loader_type = self._load_checkpoint_metadata(checkpoint_file)

                models[model_id] = ModelInfo(
                    model_id=model_id,
                    checkpoint_path=str(checkpoint_file),
                    size_bytes=size_bytes,
                    sha256=sha256,
                    config=config,
                    status="discovered_unvalidated",
                    languages=[],
                    capabilities=["text_generation"],
                    loader_type=loader_type,
                    params=params
                )
                print(f"Discovered {model_id}: {size_bytes} bytes")

        self.models = models
        return models
    
    def _compute_sha256(self, filepath: str) -> str:
        """Compute SHA256 hash of a file"""
        import hashlib
        sha256_hash = hashlib.sha256()
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    def _load_checkpoint_metadata(self, checkpoint_path: str) -> Tuple[Dict, int, str]:
        """Load checkpoint and extract metadata"""
        try:
            ckpt = torch.load(checkpoint_path, map_location="cpu", weights_only=False)

            if isinstance(ckpt, dict):
                config = ckpt.get("config", {})
                metadata = ckpt.get("metadata", {})

                # Determine loader type based on structure
                if "model_state_dict" in ckpt:
                    # Standard training checkpoint
                    state_dict = ckpt["model_state_dict"]
                    loader_type = "standard"
                else:
                    # Direct state dict
                    state_dict = ckpt
                    loader_type = "direct"

                # Count parameters
                params = 0
                if state_dict:
                    for key, tensor in state_dict.items():
                        if hasattr(tensor, 'numel'):
                            params += tensor.numel()

                return config, params, loader_type
            else:
                return {}, 0, "unknown"

        except Exception as e:
            print(f"Failed to load checkpoint metadata: {e}")
            return {}, 0, "load_failed"

    def _infer_capabilities(self, status: str) -> List[str]:
        """Infer capabilities from model status"""
        status_lower = status.lower()
        capabilities = ["text_generation"]

        if "reasoning" in status_lower:
            capabilities.append("reasoning")
        if "math" in status_lower:
            capabilities.append("math")
        if "knowledge" in status_lower:
            capabilities.append("knowledge")
        if "primary" in status_lower:
            capabilities.append("general_purpose")

        return capabilities
    
    def get_model(self, model_id: str) -> Optional[ModelInfo]:
        """Get model info by ID"""
        return self.models.get(model_id)

    def list_models(self) -> List[str]:
        """List all discovered model IDs"""
        return list(self.models.keys())

    def validate_against_registry(self) -> Dict[str, Tuple[bool, str]]:
        """Validate discovered models against registry definitions"""
        validation_results = {}

        if not self.registry:
            print("No registry loaded for validation")
            return validation_results

        for model_id, info in self.models.items():
            reg_def = self.registry.get(model_id)
            if not reg_def:
                validation_results[model_id] = (False, "not in registry")
                continue

            # Check SHA256
            expected_sha = reg_def.get("checkpoint_sha256", "")
            actual_sha = info.sha256

            if expected_sha and len(expected_sha) == 64:
                sha_match = actual_sha == expected_sha
            elif expected_sha:
                sha_match = actual_sha.startswith(expected_sha)
            else:
                sha_match = True  # No hash specified

            # Check params
            expected_params = reg_def.get("expected_params", 0)
            params_match = info.params == expected_params if expected_params else True

            status = sha_match and params_match
            issues = []
            if not sha_match:
                issues.append("sha256_mismatch")
            if not params_match:
                issues.append(f"params_mismatch: {info.params} vs {expected_params}")

            validation_results[model_id] = (status, ", ".join(issues) if issues else "ok")

        return validation_results

if __name__ == "__main__":
    discovery = DynamicModelDiscovery()
    models = discovery.discover_models()
    print(f"\nTotal models discovered: {len(models)}")

    for model_id, info in models.items():
        print(f"\n{model_id}:")
        print(f"  Path: {info.checkpoint_path}")
        print(f"  Size: {info.size_bytes:,} bytes")
        print(f"  SHA256: {info.sha256[:16]}...")
        print(f"  Params: {info.params:,}")
        print(f"  Loader: {info.loader_type}")
        print(f"  Status: {info.status}")
        print(f"  Languages: {info.languages}")
        print(f"  Capabilities: {info.capabilities}")

    # Validate against registry
    print("\n--- Registry Validation ---")
    validation = discovery.validate_against_registry()
    for model_id, (valid, issues) in validation.items():
        status = "VALID" if valid else "INVALID"
        print(f"{model_id}: {status} ({issues})")
