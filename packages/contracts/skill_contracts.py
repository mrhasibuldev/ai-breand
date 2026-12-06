"""
NexusAI Skill Contracts
Universal skill interface and data structures

Creator: Hasibul Only
"""
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from enum import Enum
from datetime import datetime
import uuid

class SkillStatus(str, Enum):
    PENDING = "pending"
    VALIDATING = "validating"
    WAITING_FOR_APPROVAL = "waiting_for_approval"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMED_OUT = "timed_out"
    BLOCKED = "blocked"

class SkillDefinition(BaseModel):
    skill_id: str
    name: str
    description: str
    category: str
    version: str = "1.0"
    input_schema: Dict[str, Any] = Field(default_factory=dict)
    output_schema: Dict[str, Any] = Field(default_factory=dict)
    required_capabilities: List[str] = Field(default_factory=list)
    required_models: List[str] = Field(default_factory=list)
    dependencies: List[str] = Field(default_factory=list)
    permission_requirements: str = "none"  # none, read, write, admin
    execution_handler: str  # Function name or module path
    timeout_ms: int = 30000
    retry_policy: str = "none"  # none, fixed, exponential
    resource_requirements: Dict[str, Any] = Field(default_factory=dict)
    enabled_status: bool = True
    health_status: str = "unknown"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class SkillInput(BaseModel):
    skill_id: str
    account_id: str
    execution_id: str
    input_data: Dict[str, Any]
    context: Dict[str, Any] = Field(default_factory=dict)

class SkillContext(BaseModel):
    account_id: str
    user_permissions: List[str] = Field(default_factory=list)
    available_models: List[str] = Field(default_factory=list)
    memory_context: Dict[str, Any] = Field(default_factory=dict)
    knowledge_context: List[Dict[str, Any]] = Field(default_factory=list)

class SkillExecutionRequest(BaseModel):
    skill_id: str
    skill_version: str
    input: SkillInput
    context: SkillContext

class SkillExecutionResult(BaseModel):
    execution_id: str
    skill_id: str
    skill_version: str
    status: SkillStatus
    output: Any = None
    error: Optional[str] = None
    execution_duration_ms: float = 0.0
    resource_usage: Dict[str, Any] = Field(default_factory=dict)
    provenance: Dict[str, Any] = Field(default_factory=dict)
    verification_result: str = "not_verified"

class SkillError(BaseModel):
    error_type: str
    error_message: str
    error_code: str
    retryable: bool = False
    stack_trace: Optional[str] = None

class SkillHealth(BaseModel):
    skill_id: str
    status: str  # healthy, degraded, unhealthy, unknown
    last_execution_time: Optional[datetime] = None
    last_execution_status: Optional[str] = None
    success_rate: float = 0.0
    average_duration_ms: float = 0.0

class SkillPermission(BaseModel):
    permission_level: int  # 0-3
    allowed_agents: List[str] = Field(default_factory=list)
    requires_approval: bool = False
    approval_scope: str = "none"  # none, operation, task, global
