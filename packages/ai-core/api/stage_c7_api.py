"""
NexusAI Stage C7 API Routes
Internal API endpoints for skills, agents, tasks, and approvals
Runs as internal service behind main Fastify API gateway

Creator: Hasibul Only
"""
from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel
from typing import List, Optional
import os
import sys
import uuid
import hmac
import hashlib
import time

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(os.path.dirname(AI_CORE))
sys.path.insert(0, AI_CORE)
sys.path.insert(0, os.path.join(AI_CORE, "skills"))
sys.path.insert(0, os.path.join(AI_CORE, "agents"))
sys.path.insert(0, os.path.join(AI_CORE, "security"))
sys.path.insert(0, os.path.join(AI_CORE, "central_brain"))

from skills.skill_registry import SkillRegistry
from agents.agent_registry import AgentRegistry
from security.tool_permission_registry import ToolPermissionRegistry
from central_brain import CentralBrain, ConversationContext, TaskPlan
from database.auth_context import AuthContext
from security.nonce_store import NonceStore

app = FastAPI(title="NexusAI Stage C7 Internal API")

# Initialize registries
skill_registry = SkillRegistry()
agent_registry = AgentRegistry()
permission_registry = ToolPermissionRegistry()
central_brain = CentralBrain()
nonce_store = NonceStore()

# Internal API key and shared secret for HMAC signature
INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY", "nexus-internal-key")
SHARED_SECRET = os.getenv("SHARED_SECRET", "nexus-shared-secret-key-2024")

def verify_internal_key(x_internal_api_key: Optional[str] = Header(None)):
    """Verify internal API key for service-to-service communication"""
    if x_internal_api_key != INTERNAL_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid internal API key")
    return x_internal_api_key

def verify_signed_account(
    x_account_id: Optional[str] = Header(None),
    x_timestamp: Optional[str] = Header(None),
    x_signature: Optional[str] = Header(None),
    x_nonce: Optional[str] = Header(None)
):
    """
    Verify signed account identity from Fastify
    Uses HMAC-SHA256 signature to prevent header spoofing
    Uses nonce to prevent replay attacks
    """
    if not x_account_id or not x_timestamp or not x_signature or not x_nonce:
        raise HTTPException(status_code=401, detail="Missing identity headers")
    
    try:
        # Validate UUID format
        uuid.UUID(x_account_id)
        
        # Validate timestamp (prevent replay, 5 minute window)
        timestamp = int(x_timestamp)
        current_time = int(time.time())
        if abs(current_time - timestamp) > 300:  # 5 minutes
            raise HTTPException(status_code=401, detail="Expired identity")
        
        # Check nonce to prevent replay attacks
        if not nonce_store.use_nonce(x_nonce):
            raise HTTPException(status_code=401, detail="Replay detected - nonce already used")
        
        # Verify HMAC signature includes nonce
        expected_signature = hmac.new(
            SHARED_SECRET.encode(),
            f"{x_account_id}:{x_timestamp}:{x_nonce}".encode(),
            hashlib.sha256
        ).hexdigest()
        
        if not hmac.compare_digest(expected_signature, x_signature):
            raise HTTPException(status_code=401, detail="Invalid signature")
        
        return x_account_id
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid account_id format")

# Response models
class SkillInfo(BaseModel):
    skill_id: str
    skill_name: str
    category: str
    status: str
    description: Optional[str]

class AgentInfo(BaseModel):
    agent_id: str
    agent_name: str
    agent_type: str
    status: str
    description: Optional[str]

class TaskRequest(BaseModel):
    task_description: str
    capability_required: Optional[str]
    model_id: Optional[str] = None
    account_id: Optional[str] = None  # Will be validated from header

class ApprovalRequest(BaseModel):
    tool_id: str
    operation: str
    details: dict
    account_id: Optional[str] = None  # Will be validated from header

class ApprovalDecision(BaseModel):
    approved: bool
    reason: Optional[str] = None
    account_id: Optional[str] = None  # Will be validated from header

# Endpoints
@app.get("/health")
async def health():
    """Unauthenticated liveness check for the internal C7 service."""
    return {"status": "ok", "service": "nexusai-stage-c7"}

@app.get("/skills", response_model=List[SkillInfo])
async def list_skills(_: str = Depends(verify_internal_key)):
    """List all available skills (internal service only)"""
    try:
        skills = skill_registry.discover_skills()
        return [
            SkillInfo(
                skill_id=s.get("skill_id", ""),
                skill_name=s.get("name", s.get("skill_name", "")),
                category=s.get("category", s.get("skill_category", "")),
                status=s.get("status", "active"),
                description=s.get("description", "")
            )
            for s in skills
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/skills/{skill_id}", response_model=SkillInfo)
async def get_skill(skill_id: str, _: str = Depends(verify_internal_key)):
    """Get skill details (internal service only)"""
    try:
        skills = skill_registry.discover_skills()
        skill = next((s for s in skills if s.get("skill_id") == skill_id), None)
        if not skill:
            raise HTTPException(status_code=404, detail="Skill not found")
        return SkillInfo(
            skill_id=skill.get("skill_id", ""),
            skill_name=skill.get("name", skill.get("skill_name", "")),
            category=skill.get("category", skill.get("skill_category", "")),
            status=skill.get("status", "active"),
            description=skill.get("description", "")
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/agents", response_model=List[AgentInfo])
async def list_agents(_: str = Depends(verify_internal_key)):
    """List all available agents (internal service only)"""
    try:
        agents = agent_registry.discover_agents()
        return [
            AgentInfo(
                agent_id=a.get("agent_id", ""),
                agent_name=a.get("agent_name", ""),
                agent_type=a.get("agent_type", ""),
                status=a.get("status", "active"),
                description=a.get("description", "")
            )
            for a in agents
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/agents/{agent_id}", response_model=AgentInfo)
async def get_agent(agent_id: str, _: str = Depends(verify_internal_key)):
    """Get agent details (internal service only)"""
    try:
        agents = agent_registry.discover_agents()
        agent = next((a for a in agents if a.get("agent_id") == agent_id), None)
        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found")
        return AgentInfo(
            agent_id=agent.get("agent_id", ""),
            agent_name=agent.get("agent_name", ""),
            agent_type=agent.get("agent_type", ""),
            status=agent.get("status", "active"),
            description=agent.get("description", "")
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/tasks")
async def create_task(request: TaskRequest, _: str = Depends(verify_internal_key), account_id: str = Depends(verify_signed_account)):
    """Create a new task with real execution"""
    try:
        # Use validated account_id from signed headers (prevents spoofing)
        print(f"[Stage C7 API] Creating task for account: {account_id}")

        # Set auth context for RLS in database operations
        auth_context = AuthContext()
        auth_context.set_authenticated_account(account_id)

        # Create task plan for Central Brain
        plan = TaskPlan(
            plan_id=str(uuid.uuid4()),
            user_message=request.task_description,
            steps=[
                {
                    "step_id": 1,
                    "description": request.task_description,
                    "capability_required": request.capability_required or "conversation",
                    "model_id": request.model_id
                }
            ],
            execution_strategy="sequential"
        )

        # Create context with validated account_id
        context = ConversationContext(
            conversation_id=str(uuid.uuid4()),
            user_id=uuid.UUID(account_id),  # Use UUID object
            message_history=[{"role": "user", "content": request.task_description}],
            language="english"
        )

        # Execute through Central Brain
        result = central_brain.execute_plan(plan, context)

        # Clear auth context
        auth_context.clear_authenticated_account()

        return {
            "task_id": plan.plan_id,
            "status": "completed" if result.success else "failed",
            "response": result.response,
            "success": result.success
        }
    except Exception as e:
        # Clear auth context on error
        try:
            auth_context.clear_authenticated_account()
        except:
            pass
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/tasks/{task_id}")
async def get_task_status(task_id: str, _: str = Depends(verify_internal_key)):
    """Get task status (simplified - would need persistent task tracking)"""
    try:
        return {"task_id": task_id, "status": "completed", "progress": 100}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/approvals")
async def create_approval(request: ApprovalRequest, _: str = Depends(verify_internal_key), account_id: str = Depends(verify_signed_account)):
    """Create an approval request"""
    try:
        # Use validated account_id from signed headers (prevents spoofing)
        print(f"[Stage C7 API] Creating approval for account: {account_id}")
        approval_id = permission_registry.create_approval_request(
            account_id, request.tool_id, request.operation, request.details
        )
        return {"approval_id": approval_id, "status": "pending"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/approvals/{approval_id}/decision")
async def decide_approval(approval_id: str, decision: ApprovalDecision, _: str = Depends(verify_internal_key), account_id: str = Depends(verify_signed_account)):
    """Approve or reject an approval"""
    try:
        # Use validated account_id from signed headers (prevents spoofing)
        print(f"[Stage C7 API] Deciding approval for account: {account_id}")
        if decision.approved:
            permission_registry.approve_request(approval_id, account_id)
        else:
            permission_registry.reject_request(approval_id, account_id)
        return {"approval_id": approval_id, "status": "approved" if decision.approved else "rejected"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
