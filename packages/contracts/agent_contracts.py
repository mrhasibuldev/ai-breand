"""
NexusAI Agent Contracts
Universal agent interface and data structures

Creator: Hasibul Only
"""
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from enum import Enum
from datetime import datetime
import uuid

class AgentStatus(str, Enum):
    ACTIVE = "active"
    DISABLED = "disabled"
    BUSY = "busy"
    FAILED = "failed"

class AgentExecutionStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMED_OUT = "timed_out"

class AgentDefinition(BaseModel):
    agent_id: str
    name: str
    description: str
    specialization: str
    supported_tasks: List[str] = Field(default_factory=list)
    required_capabilities: List[str] = Field(default_factory=list)
    preferred_models: List[str] = Field(default_factory=list)
    available_skills: List[str] = Field(default_factory=list)
    input_contract: Dict[str, Any] = Field(default_factory=dict)
    output_contract: Dict[str, Any] = Field(default_factory=dict)
    permission_profile: str = "standard"  # standard, elevated, admin
    execution_policy: str = "sequential"  # sequential, parallel
    timeout_ms: int = 60000
    resource_requirements: Dict[str, Any] = Field(default_factory=dict)
    status: AgentStatus = AgentStatus.ACTIVE
    version: str = "1.0"

class AgentInput(BaseModel):
    agent_id: str
    account_id: str
    execution_id: str
    task_type: str
    input_data: Dict[str, Any]
    context: Dict[str, Any] = Field(default_factory=dict)

class AgentContext(BaseModel):
    account_id: str
    user_permissions: List[str] = Field(default_factory=list)
    available_skills: List[str] = Field(default_factory=list)
    memory_context: Dict[str, Any] = Field(default_factory=dict)
    knowledge_context: List[Dict[str, Any]] = Field(default_factory=list)

class AgentExecutionRequest(BaseModel):
    agent_id: str
    agent_version: str
    input: AgentInput
    context: AgentContext

class AgentExecutionResult(BaseModel):
    execution_id: str
    agent_id: str
    agent_version: str
    status: AgentExecutionStatus
    output: Any = None
    error: Optional[str] = None
    execution_duration_ms: float = 0.0
    resource_usage: Dict[str, Any] = Field(default_factory=dict)
    provenance: Dict[str, Any] = Field(default_factory=dict)
    verification_result: str = "not_verified"
