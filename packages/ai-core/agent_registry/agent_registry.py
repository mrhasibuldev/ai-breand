"""
NexusAI Agent Registry - Agent Management

Responsibilities:
- Register autonomous agents
- Task delegation
- Progress tracking
- Result verification

Creator: Hasibul only
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from enum import Enum
import uuid


class AgentStatus(Enum):
    """Agent execution status"""
    IDLE = "idle"
    PLANNING = "planning"
    EXECUTING = "executing"
    WAITING = "waiting"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class Agent:
    """Agent definition"""
    agent_id: str
    name: str
    description: str
    capabilities: List[str]
    model_dependencies: List[str] = field(default_factory=list)
    tool_dependencies: List[str] = field(default_factory=list)
    requires_permission: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentTask:
    """Task for an agent"""
    task_id: str
    agent_id: str
    user_id: str
    description: str
    input_data: Dict[str, Any] = field(default_factory=dict)
    steps: List[Dict[str, Any]] = field(default_factory=list)
    status: AgentStatus = AgentStatus.IDLE
    created_at: float = field(default_factory=lambda: 0)
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    result: Optional[Any] = None
    error: Optional[Dict[str, Any]] = None
    progress: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentExecution:
    """Agent execution tracking"""
    execution_id: str
    task_id: str
    agent_id: str
    user_id: str
    status: AgentStatus
    steps_completed: int = 0
    total_steps: int = 0
    logs: List[str] = field(default_factory=list)
    result: Optional[Any] = None
    error: Optional[Dict[str, Any]] = None
    created_at: float = field(default_factory=lambda: 0)
    started_at: Optional[float] = None
    completed_at: Optional[float] = None


class AgentRegistry:
    """
    NexusAI Agent Registry
    
    Manages autonomous agents that can perform multi-step tasks.
    """

    def __init__(self):
        self.agents: Dict[str, Agent] = {}
        self.active_tasks: Dict[str, AgentTask] = {}
        self.completed_tasks: List[AgentTask] = []
        self.agent_permissions: Dict[str, Dict[str, bool]] = {}  # user_id -> {agent_id: allowed}

    def register_agent(self, agent: Agent) -> bool:
        """
        Register an agent.
        
        Returns:
            True if registered, False if agent_id already exists
        """
        if agent.agent_id in self.agents:
            return False
        
        self.agents[agent.agent_id] = agent
        return True

    def unregister_agent(self, agent_id: str) -> bool:
        """
        Unregister an agent.
        
        Returns:
            True if unregistered, False if agent_id not found
        """
        if agent_id not in self.agents:
            return False
        
        del self.agents[agent_id]
        return True

    def get_agent(self, agent_id: str) -> Optional[Agent]:
        """
        Get an agent by ID.
        
        Returns:
            Agent or None if not found
        """
        return self.agents.get(agent_id)

    def list_agents(self, capability: Optional[str] = None) -> List[Agent]:
        """
        List all agents or agents with a specific capability.
        
        Returns:
            List of Agent
        """
        if capability:
            return [a for a in self.agents.values() if capability in a.capabilities]
        
        return list(self.agents.values())

    def grant_permission(self, user_id: str, agent_id: str) -> bool:
        """
        Grant permission for a user to use an agent.
        
        Returns:
            True if granted, False if agent not found
        """
        if agent_id not in self.agents:
            return False
        
        if user_id not in self.agent_permissions:
            self.agent_permissions[user_id] = {}
        
        self.agent_permissions[user_id][agent_id] = True
        return True

    def revoke_permission(self, user_id: str, agent_id: str) -> bool:
        """
        Revoke permission for a user to use an agent.
        
        Returns:
            True if revoked, False if permission not found
        """
        if user_id not in self.agent_permissions:
            return False
        
        if agent_id not in self.agent_permissions[user_id]:
            return False
        
        del self.agent_permissions[user_id][agent_id]
        return True

    def has_permission(self, user_id: str, agent_id: str) -> bool:
        """
        Check if a user has permission to use an agent.
        
        Returns:
            True if permission granted, False otherwise
        """
        if user_id not in self.agent_permissions:
            return False
        
        return self.agent_permissions[user_id].get(agent_id, False)

    def create_task(self, agent_id: str, user_id: str, description: str, input_data: Optional[Dict[str, Any]] = None) -> Optional[str]:
        """
        Create a task for an agent.
        
        Returns:
            task_id or None if agent not found or permission denied
        """
        agent = self.get_agent(agent_id)
        if not agent:
            return None
        
        if agent.requires_permission and not self.has_permission(user_id, agent_id):
            return None
        
        task_id = str(uuid.uuid4())
        task = AgentTask(
            task_id=task_id,
            agent_id=agent_id,
            user_id=user_id,
            description=description,
            input_data=input_data or {}
        )
        
        self.active_tasks[task_id] = task
        return task_id

    def get_task(self, task_id: str) -> Optional[AgentTask]:
        """
        Get a task by ID.
        
        Returns:
            AgentTask or None if not found
        """
        if task_id in self.active_tasks:
            return self.active_tasks[task_id]
        
        for task in self.completed_tasks:
            if task.task_id == task_id:
                return task
        
        return None

    def update_task_status(self, task_id: str, status: AgentStatus, progress: float = 0.0, result: Optional[Any] = None, error: Optional[Dict[str, Any]] = None) -> bool:
        """
        Update task status.
        
        Returns:
            True if updated, False if task not found
        """
        task = self.get_task(task_id)
        if not task:
            return False
        
        task.status = status
        task.progress = progress
        
        if result is not None:
            task.result = result
        
        if error is not None:
            task.error = error
        
        if status == AgentStatus.COMPLETED or status == AgentStatus.FAILED or status == AgentStatus.CANCELLED:
            task.completed_at = 0  # Would be datetime.now().timestamp()
            if task_id in self.active_tasks:
                self.completed_tasks.append(self.active_tasks[task_id])
                del self.active_tasks[task_id]
        
        return True

    def cancel_task(self, task_id: str) -> bool:
        """
        Cancel a task.
        
        Returns:
            True if cancelled, False if task not found or already completed
        """
        task = self.get_task(task_id)
        if not task:
            return False
        
        if task.status in [AgentStatus.COMPLETED, AgentStatus.FAILED, AgentStatus.CANCELLED]:
            return False
        
        return self.update_task_status(task_id, AgentStatus.CANCELLED)

    def get_user_tasks(self, user_id: str, status: Optional[AgentStatus] = None) -> List[AgentTask]:
        """
        Get all tasks for a user.
        
        Returns:
            List of AgentTask
        """
        tasks = list(self.active_tasks.values()) + self.completed_tasks
        
        tasks = [t for t in tasks if t.user_id == user_id]
        
        if status:
            tasks = [t for t in tasks if t.status == status]
        
        return tasks

    def get_active_tasks(self, agent_id: Optional[str] = None) -> List[AgentTask]:
        """
        Get all active tasks.
        
        Returns:
            List of AgentTask
        """
        tasks = list(self.active_tasks.values())
        
        if agent_id:
            tasks = [t for t in tasks if t.agent_id == agent_id]
        
        return tasks
