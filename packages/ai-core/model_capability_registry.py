"""
NexusAI Model Capability Registry
Evidence-based capability tracking for all registered models

Creator: Hasibul Only
"""
import os
import sys
import json
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Set
from datetime import datetime
from enum import Enum

AI_CORE = os.path.dirname(os.path.abspath(__file__))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

ML_SERVICE_PATH = os.path.join(AI_CORE, "ml-service")
if ML_SERVICE_PATH not in sys.path:
    sys.path.insert(0, ML_SERVICE_PATH)


class CapabilityStatus(Enum):
    """Status of a capability"""
    NOT_TESTED = "not_tested"
    VERIFIED = "verified"
    FAILED = "failed"
    PARTIAL = "partial"
    UNKNOWN = "unknown"


@dataclass
class CapabilityRecord:
    """Record of a model's capability"""
    capability: str
    status: CapabilityStatus
    verified_at: Optional[str] = None
    test_results: Dict = field(default_factory=dict)
    known_limitations: List[str] = field(default_factory=list)
    quality_score: float = 0.0  # 0-100 based on tests


@dataclass
class ModelCapabilityProfile:
    """Complete capability profile for a model"""
    model_id: str
    model_name: str
    architecture: str
    total_params: int
    supported_languages: List[str]
    input_types: List[str]
    output_types: List[str]
    context_length: int
    inference_status: str
    cpu_compatible: bool
    gpu_compatible: bool
    capabilities: Dict[str, CapabilityRecord] = field(default_factory=dict)
    evaluation_status: str = "NOT_EVALUATED"
    last_updated: str = field(default_factory=lambda: datetime.utcnow().isoformat())


class ModelCapabilityRegistry:
    """Registry for evidence-based model capabilities"""

    def __init__(self, model_registry=None):
        self.model_registry = model_registry
        self.profiles: Dict[str, ModelCapabilityProfile] = {}
        self._load_from_registry()

    def _load_from_registry(self):
        """Load initial capability profiles from existing model registry"""
        if not self.model_registry:
            try:
                from model_registry import ModelRegistry
                self.model_registry = ModelRegistry()
            except Exception as e:
                print(f"[CapabilityRegistry] Failed to load model registry: {e}")
                return

        for model_id, model_def in self.model_registry._models.items():
            # Infer capabilities from model status
            capabilities = {}
            status = model_def.get("status", "")

            # Base capability
            capabilities["text_generation"] = CapabilityRecord(
                capability="text_generation",
                status=CapabilityStatus.VERIFIED if model_def.get("runtime_status") == "validated" else CapabilityStatus.NOT_TESTED,
                verified_at=datetime.utcnow().isoformat() if model_def.get("runtime_status") == "validated" else None,
                quality_score=50.0  # Default score
            )

            # Infer specialized capabilities from status
            if "reasoning" in status.lower():
                capabilities["reasoning"] = CapabilityRecord(
                    capability="reasoning",
                    status=CapabilityStatus.NOT_TESTED,  # Requires actual testing
                    quality_score=0.0
                )

            if "math" in status.lower():
                capabilities["math"] = CapabilityRecord(
                    capability="math",
                    status=CapabilityStatus.NOT_TESTED,
                    quality_score=0.0
                )

            if "knowledge" in status.lower():
                capabilities["knowledge"] = CapabilityRecord(
                    capability="knowledge",
                    status=CapabilityStatus.NOT_TESTED,
                    quality_score=0.0
                )

            if "primary" in status.lower():
                capabilities["general_purpose"] = CapabilityRecord(
                    capability="general_purpose",
                    status=CapabilityStatus.NOT_TESTED,
                    quality_score=0.0
                )

            profile = ModelCapabilityProfile(
                model_id=model_id,
                model_name=model_def.get("name", model_id),
                architecture=model_def.get("architecture", "unknown"),
                total_params=model_def.get("expected_params", 0),
                supported_languages=model_def.get("languages", []),
                input_types=["text"],
                output_types=["text"],
                context_length=model_def.get("max_len", 512),
                inference_status=model_def.get("runtime_status", "unknown"),
                cpu_compatible=True,  # All current models are CPU-compatible
                gpu_compatible=True,  # PyTorch models can use GPU if available
                capabilities=capabilities,
                evaluation_status="NOT_EVALUATED"
            )

            self.profiles[model_id] = profile

    def verify_capability(self, model_id: str, capability: str, test_results: Dict,
                        status: CapabilityStatus, quality_score: float = 0.0,
                        limitations: List[str] = None) -> bool:
        """
        Record verification results for a capability

        Returns:
            True if capability was recorded successfully
        """
        if model_id not in self.profiles:
            print(f"[CapabilityRegistry] Unknown model: {model_id}")
            return False

        if capability not in self.profiles[model_id].capabilities:
            print(f"[CapabilityRegistry] Capability {capability} not registered for {model_id}")
            return False

        record = self.profiles[model_id].capabilities[capability]
        record.status = status
        record.verified_at = datetime.utcnow().isoformat()
        record.test_results = test_results
        record.quality_score = quality_score
        if limitations:
            record.known_limitations.extend(limitations)

        self.profiles[model_id].last_updated = datetime.utcnow().isoformat()
        print(f"[CapabilityRegistry] Verified {capability} for {model_id}: {status.value} (score: {quality_score})")
        return True

    def get_model_profile(self, model_id: str) -> Optional[ModelCapabilityProfile]:
        """Get capability profile for a model"""
        return self.profiles.get(model_id)

    def get_capability_status(self, model_id: str, capability: str) -> Optional[CapabilityStatus]:
        """Get verification status for a specific capability"""
        profile = self.profiles.get(model_id)
        if not profile:
            return None
        record = profile.capabilities.get(capability)
        if not record:
            return None
        return record.status

    def list_models_by_capability(self, capability: str, min_quality: float = 0.0) -> List[str]:
        """List models that have a verified capability with minimum quality"""
        models = []
        for model_id, profile in self.profiles.items():
            record = profile.capabilities.get(capability)
            if record and record.status == CapabilityStatus.VERIFIED and record.quality_score >= min_quality:
                models.append(model_id)
        return models

    def export_report(self) -> Dict:
        """Export capability registry as JSON report"""
        return {
            "generated_at": datetime.utcnow().isoformat(),
            "total_models": len(self.profiles),
            "profiles": {mid: asdict(profile) for mid, profile in self.profiles.items()}
        }

    def save_report(self, filepath: str):
        """Save capability report to file"""
        report = self.export_report()
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, default=str)
        print(f"[CapabilityRegistry] Saved report to {filepath}")


if __name__ == "__main__":
    print("=" * 60)
    print("Model Capability Registry Test")
    print("=" * 60)

    registry = ModelCapabilityRegistry()
    print(f"\nLoaded {len(registry.profiles)} model profiles")

    for model_id, profile in registry.profiles.items():
        print(f"\n{model_id} ({profile.model_name}):")
        print(f"  Architecture: {profile.architecture}")
        print(f"  Params: {profile.total_params:,}")
        print(f"  Languages: {profile.supported_languages}")
        print(f"  Capabilities:")
        for cap, record in profile.capabilities.items():
            print(f"    - {cap}: {record.status.value} (score: {record.quality_score})")

    print("\n" + "=" * 60)
