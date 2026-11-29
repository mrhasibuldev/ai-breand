"""
NexusAI Model Execution Tracker

Provides authoritative model execution records for every request.
Tracks the actual generating model, checkpoint identity, and execution path.
"""

import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum

class ExecutionType(Enum):
    NEURAL_MODEL = "NEURAL_MODEL"
    DETERMINISTIC_HANDLER = "DETERMINISTIC_HANDLER"
    TOOL = "TOOL"
    RETRIEVAL = "RETRIEVAL"
    FALLBACK = "FALLBACK"
    VERIFICATION_MODEL = "VERIFICATION_MODEL"

class VerificationStatus(Enum):
    GENERATING = "GENERATING"
    SEARCHING = "SEARCHING"
    VERIFYING = "VERIFYING"
    VERIFIED = "VERIFIED"
    PARTIALLY_VERIFIED = "PARTIALLY_VERIFIED"
    UNCERTAIN = "UNCERTAIN"
    FAILED = "FAILED"

@dataclass
class ModelExecutionRecord:
    """Authoritative record of model execution for a single request."""
    
    # Request metadata
    request_id: str
    timestamp: float
    user_message: str
    
    # Model selection
    requested_mode: str  # "auto" or specific model_id
    selected_model: Optional[str]  # Model selected by orchestrator
    user_selected_model: Optional[str]  # Model explicitly selected by user
    
    # Actual execution
    actual_generating_model: Optional[str]  # Model that actually generated response
    checkpoint_identity: Optional[str]  # SHA256 or checkpoint identifier
    checkpoint_path: Optional[str]  # Full path to checkpoint
    execution_type: ExecutionType  # Type of execution
    
    # Model details
    model_name: Optional[str]
    model_architecture: Optional[str]
    model_params: Optional[int]
    model_status: Optional[str]
    
    # Verification
    verification_models: List[str]  # Models used for verification
    verification_status: VerificationStatus
    verification_steps: List[Dict[str, Any]]
    
    # Search
    search_used: bool
    search_sources: List[Dict[str, Any]]
    search_latency_ms: float
    
    # Performance
    load_time_ms: float
    generation_time_ms: float
    total_latency_ms: float
    
    # Diagnostics
    response_source: str
    response_text: str
    fallback_used: bool
    fallback_reason: Optional[str]
    error: Optional[str]
    
    # Context
    conversation_id: Optional[str]
    history_used: bool
    memory_used: bool

class ExecutionTracker:
    """Tracks model execution across requests."""
    
    def __init__(self):
        self._records: Dict[str, ModelExecutionRecord] = {}
    
    def create_record(self, request_id: str, user_message: str, 
                     requested_mode: str = "auto",
                     user_selected_model: Optional[str] = None,
                     conversation_id: Optional[str] = None) -> ModelExecutionRecord:
        """Create a new execution record."""
        return ModelExecutionRecord(
            request_id=request_id,
            timestamp=time.time(),
            user_message=user_message,
            requested_mode=requested_mode,
            selected_model=None,
            user_selected_model=user_selected_model,
            actual_generating_model=None,
            checkpoint_identity=None,
            checkpoint_path=None,
            execution_type=ExecutionType.NEURAL_MODEL,
            model_name=None,
            model_architecture=None,
            model_params=None,
            model_status=None,
            verification_models=[],
            verification_status=VerificationStatus.GENERATING,
            verification_steps=[],
            search_used=False,
            search_sources=[],
            search_latency_ms=0,
            load_time_ms=0,
            generation_time_ms=0,
            total_latency_ms=0,
            response_source="",
            response_text="",
            fallback_used=False,
            fallback_reason=None,
            error=None,
            conversation_id=conversation_id,
            history_used=False,
            memory_used=False
        )
    
    def update_model_selection(self, record: ModelExecutionRecord, 
                                selected_model: str,
                                model_name: str,
                                model_architecture: str,
                                model_params: int,
                                model_status: str):
        """Update model selection information."""
        record.selected_model = selected_model
        record.model_name = model_name
        record.model_architecture = model_architecture
        record.model_params = model_params
        record.model_status = model_status
    
    def update_execution(self, record: ModelExecutionRecord,
                        actual_generating_model: str,
                        checkpoint_identity: str,
                        checkpoint_path: str,
                        execution_type: ExecutionType,
                        load_time_ms: float,
                        generation_time_ms: float):
        """Update actual execution information."""
        record.actual_generating_model = actual_generating_model
        record.checkpoint_identity = checkpoint_identity
        record.checkpoint_path = checkpoint_path
        record.execution_type = execution_type
        record.load_time_ms = load_time_ms
        record.generation_time_ms = generation_time_ms
        record.total_latency_ms = load_time_ms + generation_time_ms
    
    def update_response(self, record: ModelExecutionRecord,
                       response_source: str,
                       response_text: str,
                       fallback_used: bool = False,
                       fallback_reason: Optional[str] = None,
                       error: Optional[str] = None):
        """Update response information."""
        record.response_source = response_source
        record.response_text = response_text
        record.fallback_used = fallback_used
        record.fallback_reason = fallback_reason
        record.error = error
    
    def add_verification_step(self, record: ModelExecutionRecord,
                             step_name: str,
                             status: str,
                             duration_ms: float,
                             details: Optional[Dict[str, Any]] = None):
        """Add a verification step."""
        record.verification_steps.append({
            "name": step_name,
            "status": status,
            "duration_ms": duration_ms,
            "timestamp": time.time(),
            "details": details or {}
        })
    
    def update_verification_status(self, record: ModelExecutionRecord,
                                    status: VerificationStatus):
        """Update overall verification status."""
        record.verification_status = status
    
    def add_verification_model(self, record: ModelExecutionRecord, model_id: str):
        """Add a model used for verification."""
        if model_id not in record.verification_models:
            record.verification_models.append(model_id)
    
    def add_search_source(self, record: ModelExecutionRecord,
                         source: Dict[str, Any]):
        """Add a search source."""
        record.search_used = True
        record.search_sources.append(source)
    
    def update_verification(self, record: ModelExecutionRecord,
                          verification_status: str,
                          verification_steps: List[str],
                          verification_models: List[str]):
        """Update verification information."""
        record.verification_status = VerificationStatus(verification_status)
        record.verification_steps = [{"name": step, "status": "completed"} for step in verification_steps]
        record.verification_models = verification_models
    
    def update_search_info(self, record: ModelExecutionRecord,
                          search_used: bool,
                          search_query: str,
                          search_latency_ms: float,
                          search_sources: List[str],
                          search_result_count: int):
        """Update search information."""
        record.search_used = search_used
        record.search_latency_ms = search_latency_ms
        record.search_sources = [{"url": url, "query": search_query} for url in search_sources]
    
    def record_search_latency(self, record: ModelExecutionRecord, latency_ms: float):
        """Record search latency."""
        record.search_latency_ms = latency_ms
    
    def finalize(self, record: ModelExecutionRecord) -> Dict[str, Any]:
        """Finalize and return the record as a dictionary."""
        return {
            "requested_mode": record.requested_mode,
            "selected_model": record.selected_model,
            "user_selected_model": record.user_selected_model,
            "actual_generating_model": record.actual_generating_model,
            "checkpoint_identity": record.checkpoint_identity,
            "checkpoint_path": record.checkpoint_path,
            "execution_type": record.execution_type.value,
            "model_name": record.model_name,
            "model_architecture": record.model_architecture,
            "model_params": record.model_params,
            "model_status": record.model_status,
            "verification_models": record.verification_models,
            "verification_status": record.verification_status.value,
            "verification_steps": record.verification_steps,
            "search_used": record.search_used,
            "search_sources": record.search_sources,
            "search_latency_ms": record.search_latency_ms,
            "load_time_ms": record.load_time_ms,
            "generation_time_ms": record.generation_time_ms,
            "total_latency_ms": record.total_latency_ms,
            "response_source": record.response_source,
            "response_text": record.response_text,
            "fallback_used": record.fallback_used,
            "fallback_reason": record.fallback_reason,
            "error": record.error,
            "conversation_id": record.conversation_id,
            "history_used": record.history_used,
            "memory_used": record.memory_used,
            "timestamp": record.timestamp,
            "request_id": record.request_id
        }
    
    def store(self, record: ModelExecutionRecord):
        """Store the record for later retrieval."""
        self._records[record.request_id] = record
    
    def get(self, request_id: str) -> Optional[ModelExecutionRecord]:
        """Retrieve a stored record."""
        return self._records.get(request_id)

# Global tracker instance
tracker = ExecutionTracker()
