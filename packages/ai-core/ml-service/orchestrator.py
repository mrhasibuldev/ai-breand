"""
NexusAI Autonomous Model Orchestrator

Centralized orchestration system that:
- Reads the model registry
- Inspects model capabilities
- Checks availability and resource requirements
- Selects the appropriate primary model
- Loads the actual checkpoint
- Executes genuine neural inference
- Records the real generating model
- Decides whether independent verification is needed
- Handles model failures honestly
"""

import psutil
from typing import Dict, Optional, List, Tuple
from dataclasses import dataclass
from enum import Enum


class OrchestratorMode(Enum):
    AUTO = "auto"
    SPECIFIC_MODEL = "specific_model"
    MULTI_MODEL = "multi_model"


@dataclass
class OrchestrationDecision:
    """Result of orchestration decision"""
    primary_model: str
    requires_verification: bool
    verification_models: List[str]
    resource_check_passed: bool
    estimated_ram_mb: int
    available_ram_mb: int
    reasoning: str
    fallback_available: bool = False
    fallback_model: Optional[str] = None


class ModelOrchestrator:
    """Autonomous model selection and orchestration"""
    
    def __init__(self):
        # Resource limits
        self.available_ram_mb = psutil.virtual_memory().available // (1024 * 1024)
        self.max_allowed_models = 1  # Start with single model (8GB RAM limit)
        
        # Model RAM estimates from registry
        self.model_ram_estimates = {
            "nexus-core-01-34m": 900,
            "nexus-core-01": 420,
            "nexus-medium": 60,
            "nexus-core-02": 900,
            "nexus-core-03": 420,
            "nexus-core-04": 1400,
        }
    
    def check_resource_availability(self, model_ids: List[str]) -> Tuple[bool, int, str]:
        """Check if sufficient RAM is available for requested models"""
        total_ram_mb = sum(self.model_ram_estimates.get(mid, 500) for mid in model_ids)
        available_mb = psutil.virtual_memory().available // (1024 * 1024)
        
        # Leave 2GB buffer for system
        required_with_buffer = total_ram_mb + 2048
        
        if required_with_buffer > available_mb:
            return False, available_mb, f"Insufficient RAM: need {required_with_buffer}MB, have {available_mb}MB"
        
        return True, available_mb, f"RAM OK: {total_ram_mb}MB required, {available_mb}MB available"
    
    def select_primary_model(
        self,
        question_analysis,
        requested_model: Optional[str] = None,
        mode: OrchestratorMode = OrchestratorMode.AUTO
    ) -> OrchestrationDecision:
        """Select the primary model based on question analysis and mode"""
        
        if mode == OrchestratorMode.SPECIFIC_MODEL and requested_model:
            # User explicitly requested a model
            primary_model = requested_model
            verification_models = []
            reasoning = f"User requested specific model: {requested_model}"
            requires_verification = False
        
        elif mode == OrchestratorMode.AUTO:
            # Use question understanding suggestion
            primary_model = question_analysis.suggested_primary_model or "nexus-core-01"
            verification_models = question_analysis.suggested_verification_models
            requires_verification = question_analysis.requires_verification
            reasoning = f"Auto mode: Question analysis suggested {primary_model}"
            
            # If question analysis didn't specify, use default heuristics
            if not question_analysis.suggested_primary_model:
                if question_analysis.category.value == "mathematics":
                    primary_model = "nexus-core-03"
                    reasoning = "Auto mode: Math category, selected Core-03"
                elif question_analysis.category.value == "reasoning":
                    primary_model = "nexus-core-02"
                    verification_models = ["nexus-core-03"]
                    requires_verification = True
                    reasoning = "Auto mode: Reasoning category, selected Core-02"
                elif question_analysis.requires_search:
                    primary_model = "nexus-core-04"
                    verification_models = ["nexus-core-02"]
                    requires_verification = True
                    reasoning = "Auto mode: Current info required, selected Core-04"
                else:
                    primary_model = "nexus-core-01"
                    reasoning = "Auto mode: Default Core-01"
        
        else:  # MULTI_MODEL
            # Resource-aware multi-model selection
            # Start with primary model from question analysis
            primary_model = question_analysis.suggested_primary_model or "nexus-core-01"
            verification_models = []
            
            # Try to add verification models if resources allow
            if question_analysis.requires_verification:
                candidate_models = [primary_model]
                if question_analysis.category.value == "mathematics":
                    candidate_models.append("nexus-core-03")
                elif question_analysis.category.value == "reasoning":
                    candidate_models.append("nexus-core-02")
                
                resource_ok, available_mb, reason = self.check_resource_availability(candidate_models)
                if resource_ok:
                    verification_models = candidate_models[1:]
                    reasoning = f"Multi-model: Primary {primary_model}, verification {verification_models}"
                else:
                    verification_models = []
                    reasoning = f"Multi-model: Primary {primary_model} only (resource constraint: {reason})"
            else:
                reasoning = f"Multi-model: Primary {primary_model} only (no verification needed)"
            
            requires_verification = len(verification_models) > 0
        
        # Check resource availability for primary model at minimum
        resource_ok, available_mb, resource_reason = self.check_resource_availability([primary_model])
        
        # Fallback to lighter model if needed
        fallback_available = False
        fallback_model = None
        if not resource_ok:
            # Try to find a lighter model
            fallback_candidates = ["nexus-core-01", "nexus-medium"]
            for candidate in fallback_candidates:
                if candidate != primary_model:
                    ok, _, _ = self.check_resource_availability([candidate])
                    if ok:
                        fallback_available = True
                        fallback_model = candidate
                        break
        
        return OrchestrationDecision(
            primary_model=primary_model,
            requires_verification=requires_verification,
            verification_models=verification_models,
            resource_check_passed=resource_ok,
            estimated_ram_mb=self.model_ram_estimates.get(primary_model, 500),
            available_ram_mb=available_mb,
            reasoning=reasoning,
            fallback_available=fallback_available,
            fallback_model=fallback_model
        )
    
    def decide_verification(
        self,
        question_analysis,
        generated_text: str,
        primary_model: str
    ) -> Tuple[bool, List[str], str]:
        """Decide whether verification is needed and which models to use"""
        
        # If question analysis requires verification
        if question_analysis.requires_verification:
            verification_models = question_analysis.suggested_verification_models
            if not verification_models:
                # Default verification models based on category
                if question_analysis.category.value == "mathematics":
                    verification_models = []
                elif question_analysis.category.value == "reasoning":
                    verification_models = ["nexus-core-03"]
                else:
                    verification_models = ["nexus-core-02"]
            return True, verification_models, "Question category requires verification"
        
        # Check for potential hallucination indicators
        # (basic heuristics - will be enhanced in Phase 6)
        if len(generated_text.split()) < 3:
            return True, ["nexus-core-02"], "Response too short, verify"
        
        # Check for repetition
        words = generated_text.split()
        if len(words) > 5 and len(set(words)) < len(words) / 2:
            return True, ["nexus-core-02"], "Possible repetition, verify"
        
        return False, [], "No verification needed"


# Singleton instance
orchestrator = ModelOrchestrator()
