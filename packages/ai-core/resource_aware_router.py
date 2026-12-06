"""
NexusAI Resource-Aware Router
Routes model requests based on resource availability and constraints

Creator: Hasibul Only
"""
import os
import sys
import psutil
from dataclasses import dataclass
from typing import Dict, Optional, List
from enum import Enum

AI_CORE = os.path.dirname(os.path.abspath(__file__))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

ML_SERVICE_PATH = os.path.join(AI_CORE, "ml-service")
if ML_SERVICE_PATH not in sys.path:
    sys.path.insert(0, ML_SERVICE_PATH)


class DeviceType(Enum):
    """Available device types"""
    CPU = "cpu"
    CUDA = "cuda"
    MPS = "mps"  # Apple Silicon


@dataclass
class ResourceConstraints:
    """Resource constraints for routing"""
    max_ram_mb: float
    max_cpu_percent: float
    preferred_device: DeviceType = DeviceType.CPU
    allow_fallback: bool = True


class ResourceAwareRouter:
    """Routes model requests based on resource availability"""

    def __init__(self, model_registry=None):
        self.model_registry = model_registry
        self.current_device = DeviceType.CPU

    def get_available_memory_mb(self) -> float:
        """Get available memory in MB"""
        mem = psutil.virtual_memory()
        return mem.available / (1024 * 1024)

    def get_cpu_percent(self) -> float:
        """Get current CPU usage"""
        return psutil.cpu_percent(interval=0.1)

    def check_gpu_available(self) -> bool:
        """Check if GPU is available"""
        try:
            import torch
            return torch.cuda.is_available()
        except:
            return False

    def select_device(self, constraints: ResourceConstraints) -> DeviceType:
        """Select best device based on constraints and availability"""
        # Check if GPU is requested and available
        if constraints.preferred_device == DeviceType.CUDA:
            if self.check_gpu_available():
                return DeviceType.CUDA
            elif constraints.allow_fallback:
                print("[Router] GPU requested but unavailable, falling back to CPU")
                return DeviceType.CPU
            else:
                raise Exception("GPU requested but unavailable and fallback disabled")

        # Default to CPU
        return DeviceType.CPU

    def filter_models_by_resources(self, model_ids: List[str],
                                  constraints: ResourceConstraints) -> List[str]:
        """Filter models based on resource constraints"""
        if not self.model_registry:
            return model_ids

        available_memory = self.get_available_memory_mb()
        suitable_models = []

        for model_id in model_ids:
            model_def = self.model_registry.get(model_id)
            if not model_def:
                continue

            # Check memory requirement
            required_mb = model_def.get("ram_mb_est", 0)
            if required_mb > available_memory * 0.8:  # Leave 20% buffer
                print(f"[Router] {model_id} requires {required_mb}MB, only {available_memory:.0f}MB available")
                continue

            suitable_models.append(model_id)

        return suitable_models

    def select_model_for_request(self, capability: str, language: str,
                                constraints: ResourceConstraints) -> Optional[str]:
        """Select best model for request considering resources"""
        if not self.model_registry:
            return None

        # Get all models with capability
        candidates = []
        for model_id, model_def in self.model_registry._models.items():
            # Check capability
            status = model_def.get("status", "")
            has_capability = False
            if capability == "general_purpose" and "primary" in status:
                has_capability = True
            elif capability == "reasoning" and "reasoning" in status:
                has_capability = True
            elif capability == "math" and "math" in status:
                has_capability = True
            elif capability == "knowledge" and "knowledge" in status:
                has_capability = True
            elif capability == "text_generation":
                has_capability = True

            if not has_capability:
                continue

            # Check language
            if language not in model_def.get("languages", []):
                continue

            candidates.append((model_id, model_def))

        if not candidates:
            return None

        # Filter by resources
        candidate_ids = [mid for mid, _ in candidates]
        suitable_ids = self.filter_models_by_resources(candidate_ids, constraints)

        if not suitable_ids:
            if constraints.allow_fallback:
                # Fall back to smallest model
                suitable_ids = [min(candidate_ids, key=lambda mid: self.model_registry.get(mid).get("ram_mb_est", float('inf')))]
            else:
                return None

        # Select model with most parameters from suitable candidates
        best_model = max(suitable_ids, key=lambda mid: self.model_registry.get(mid).get("expected_params", 0))
        return best_model

    def get_resource_report(self) -> Dict:
        """Get current resource status"""
        return {
            "available_memory_mb": self.get_available_memory_mb(),
            "cpu_percent": self.get_cpu_percent(),
            "gpu_available": self.check_gpu_available(),
            "current_device": self.current_device.value,
        }


if __name__ == "__main__":
    print("=" * 60)
    print("Resource-Aware Router Test")
    print("=" * 60)

    # Initialize router
    router = ResourceAwareRouter()

    # Load registry
    try:
        from model_registry import ModelRegistry
        router.model_registry = ModelRegistry()
        print(f"\nRouter loaded with {len(router.model_registry._models)} models")
    except Exception as e:
        print(f"\nFailed to load registry: {e}")
        router.model_registry = None

    # Check resources
    print("\nResource Status:")
    report = router.get_resource_report()
    print(f"  Available Memory: {report['available_memory_mb']:.0f} MB")
    print(f"  CPU Usage: {report['cpu_percent']:.1f}%")
    print(f"  GPU Available: {report['gpu_available']}")
    print(f"  Current Device: {report['current_device']}")

    # Test model selection
    if router.model_registry:
        print("\nModel Selection Tests:")

        constraints = ResourceConstraints(
            max_ram_mb=2000,
            max_cpu_percent=80.0,
            preferred_device=DeviceType.CPU,
            allow_fallback=True
        )

        test_cases = [
            ("general_purpose", "en"),
            ("reasoning", "en"),
            ("math", "en"),
            ("knowledge", "en"),
        ]

        for capability, language in test_cases:
            model_id = router.select_model_for_request(capability, language, constraints)
            print(f"  {capability}/{language}: {model_id}")

    print("\n" + "=" * 60)
