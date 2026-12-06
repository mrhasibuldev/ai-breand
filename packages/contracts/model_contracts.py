"""
NexusAI Model Contracts
Machine-readable contracts for model operations

Creator: Hasibul Only
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Literal
from enum import Enum
from pydantic import BaseModel, Field


class ModelStatus(str, Enum):
    """Model operational status"""
    AVAILABLE = "available"
    VALIDATED = "validated"
    LOADED = "loaded"
    ACTIVE = "active"
    DISABLED = "disabled"
    INCOMPATIBLE = "incompatible"
    FAILED = "failed"


class InferenceRequest(BaseModel):
    """Standard inference request contract"""
    model_id: str = Field(..., description="Model identifier")
    prompt: str = Field(..., description="Input text prompt")
    max_new_tokens: int = Field(default=128, ge=1, le=4096, description="Maximum tokens to generate")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Sampling temperature")
    do_sample: bool = Field(default=True, description="Whether to use sampling")
    top_p: Optional[float] = Field(default=None, ge=0.0, le=1.0, description="Nucleus sampling threshold")
    top_k: Optional[int] = Field(default=None, ge=1, description="Top-k sampling threshold")
    stop_sequences: Optional[List[str]] = Field(default=None, description="Stop sequences")
    request_id: Optional[str] = Field(default=None, description="Request identifier for tracking")


class InferenceResponse(BaseModel):
    """Standard inference response contract"""
    success: bool = Field(..., description="Whether generation succeeded")
    model_id: str = Field(..., description="Model that generated the response")
    text: str = Field(..., description="Generated text")
    request_id: Optional[str] = Field(default=None, description="Request identifier")
    finish_reason: Optional[str] = Field(default=None, description="Reason generation stopped")
    input_tokens: int = Field(default=0, description="Number of input tokens")
    output_tokens: int = Field(default=0, description="Number of output tokens")
    latency_ms: float = Field(default=0.0, description="Generation latency in milliseconds")
    provenance: Dict[str, Any] = Field(default_factory=dict, description="Provenance metadata")
    error: Optional[Dict[str, Any]] = Field(default=None, description="Error details if failed")


class ModelHealth(BaseModel):
    """Model health status contract"""
    model_id: str
    status: ModelStatus
    is_loaded: bool
    memory_mb: float
    cpu_percent: Optional[float] = None
    gpu_percent: Optional[float] = None
    last_used: Optional[str] = None
    error_count: int = 0
    last_error: Optional[str] = None


class ModelCapability(BaseModel):
    """Model capability declaration"""
    capability: str
    status: Literal["verified", "partial", "failed", "not_tested"]
    quality_score: float = Field(ge=0.0, le=100.0)
    last_verified: Optional[str] = None
    limitations: List[str] = Field(default_factory=list)


class ModelRegistration(BaseModel):
    """Model registration contract"""
    model_id: str
    name: str
    architecture: str
    architecture_version: str
    checkpoint_path: str
    checkpoint_sha256: str
    expected_params: int
    config: Dict[str, Any]
    tokenizer_path: str
    tokenizer_type: str
    vocab_size: int
    max_len: int
    languages: List[str]
    ram_mb_est: int
    status: str
    capabilities: List[ModelCapability] = Field(default_factory=list)
    loader_type: str


class ErrorReport(BaseModel):
    """Standard error reporting contract"""
    error_code: str
    error_message: str
    model_id: Optional[str] = None
    request_id: Optional[str] = None
    timestamp: str
    context: Dict[str, Any] = Field(default_factory=dict)
    stack_trace: Optional[str] = None


class InferenceProvenance(BaseModel):
    """Inference provenance tracking contract"""
    request_id: str
    model_id: str
    checkpoint_sha256: str
    tokenizer_id: str
    input_text_hash: str
    output_text_hash: str
    input_tokens: int
    output_tokens: int
    generation_parameters: Dict[str, Any]
    timestamp: str
    latency_ms: float
    device: str
    memory_peak_mb: Optional[float] = None


# Validation functions
def validate_inference_request(request: InferenceRequest) -> tuple[bool, List[str]]:
    """Validate inference request"""
    errors = []

    if not request.model_id:
        errors.append("model_id is required")

    if not request.prompt or len(request.prompt.strip()) == 0:
        errors.append("prompt is required and must not be empty")

    if request.max_new_tokens < 1 or request.max_new_tokens > 4096:
        errors.append("max_new_tokens must be between 1 and 4096")

    if request.temperature < 0.0 or request.temperature > 2.0:
        errors.append("temperature must be between 0.0 and 2.0")

    if request.top_p is not None and (request.top_p < 0.0 or request.top_p > 1.0):
        errors.append("top_p must be between 0.0 and 1.0")

    if request.top_k is not None and request.top_k < 1:
        errors.append("top_k must be >= 1")

    return len(errors) == 0, errors


def validate_inference_response(response: InferenceResponse) -> tuple[bool, List[str]]:
    """Validate inference response"""
    errors = []

    if not response.model_id:
        errors.append("model_id is required")

    if response.success and not response.text:
        errors.append("text is required when success is True")

    if not response.success and not response.error:
        errors.append("error is required when success is False")

    if response.input_tokens < 0:
        errors.append("input_tokens must be >= 0")

    if response.output_tokens < 0:
        errors.append("output_tokens must be >= 0")

    if response.latency_ms < 0:
        errors.append("latency_ms must be >= 0")

    return len(errors) == 0, errors


if __name__ == "__main__":
    print("=" * 60)
    print("Model Contracts Validation Test")
    print("=" * 60)

    # Test valid request
    valid_request = InferenceRequest(
        model_id="nexus-core-01",
        prompt="Hello, how are you?",
        max_new_tokens=64,
        temperature=0.7
    )

    is_valid, errors = validate_inference_request(valid_request)
    print(f"\nValid request: {is_valid}")
    if errors:
        print(f"Errors: {errors}")

    # Test invalid request (use model_validate to avoid Pydantic exception)
    try:
        invalid_request_data = {
            "model_id": "",
            "prompt": "",
            "max_new_tokens": 5000,
            "temperature": 3.0
        }
        invalid_request = InferenceRequest.model_validate(invalid_request_data)
        is_valid, errors = validate_inference_request(invalid_request)
        print(f"\nInvalid request: {is_valid}")
        print(f"Errors: {errors}")
    except Exception as e:
        print(f"\nInvalid request rejected by Pydantic: {type(e).__name__}")

    # Test valid response
    valid_response = InferenceResponse(
        success=True,
        model_id="nexus-core-01",
        text="I am doing well, thank you!",
        input_tokens=5,
        output_tokens=8,
        latency_ms=123.4
    )

    is_valid, errors = validate_inference_response(valid_response)
    print(f"\nValid response: {is_valid}")
    if errors:
        print(f"Errors: {errors}")

    print("\n" + "=" * 60)
