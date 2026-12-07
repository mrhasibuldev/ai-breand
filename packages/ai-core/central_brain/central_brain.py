"""
NexusAI Central Brain - Orchestration Layer

Responsibilities:
- Task understanding and decomposition
- Multi-step planning
- Model selection and routing
- Sequential model execution
- Context management
- Result synthesis
- Honest error reporting

Creator: Hasibul only
"""

import os
import sys
import time
import uuid
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Tuple
from enum import Enum

# Add paths for imports
AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

ML_SERVICE_PATH = os.path.join(AI_CORE, "ml-service")
if ML_SERVICE_PATH not in sys.path:
    sys.path.insert(0, ML_SERVICE_PATH)


class ExecutionType(Enum):
    """Type of execution"""
    NEURAL = "neural"
    TOOL = "tool"
    RETRIEVAL = "retrieval"
    GENERATION_ERROR = "generation_error"
    SAFETY_REJECTION = "safety_rejection"


@dataclass
class ConversationContext:
    """Conversation context for multi-turn conversations"""
    conversation_id: str
    user_id: str
    message_history: List[Dict[str, Any]] = field(default_factory=list)
    language: str = "unknown"
    intent: str = "unknown"
    memory: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskStep:
    """Single step in a task plan"""
    step_id: int
    description: str
    capability_required: str
    model_id: Optional[str] = None
    tool_id: Optional[str] = None
    input_data: Optional[Dict[str, Any]] = None
    depends_on: List[int] = field(default_factory=list)


@dataclass
class TaskPlan:
    """Task plan for multi-step execution"""
    plan_id: str
    user_message: str
    steps: List[TaskStep]
    execution_strategy: str = "sequential"  # sequential, parallel, conditional
    estimated_steps: int = 0


@dataclass
class ExecutionTrace:
    """Execution trace for provenance tracking"""
    trace_id: str
    request_id: str
    model_id: str
    checkpoint_sha256: str
    tokenizer_id: str
    execution_type: ExecutionType
    start_time: float
    end_time: float
    latency_ms: float
    input_tokens: int
    output_tokens: int
    raw_output: str
    validation_result: str
    final_output: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionResult:
    """Result of task execution"""
    success: bool
    response: str
    trace: ExecutionTrace
    error: Optional[Dict[str, Any]] = None
    model_collaboration: List[Dict[str, Any]] = field(default_factory=list)


class CentralBrain:
    """
    NexusAI Central Brain - Orchestration Layer

    This is the central orchestration system that coordinates
    all specialized neural models, memory, and knowledge systems.
    """

    def __init__(self, model_registry=None, context_manager=None, memory_manager=None, knowledge_service=None, skill_registry=None, agent_registry=None, task_engine=None, permission_registry=None):
        if model_registry is None:
            try:
                from model_registry import ModelRegistry
                self.model_registry = ModelRegistry()
                print(f"[CentralBrain] Loaded registry with {len(self.model_registry._models)} models")
            except Exception as e:
                print(f"[CentralBrain] Failed to load model registry: {e}")
                self.model_registry = None
        else:
            self.model_registry = model_registry

        self.context_manager = context_manager
        self.device = "cpu"  # CPU-only by default, GPU optional

        # Initialize memory and knowledge services
        try:
            from memory.memory_service import UnifiedMemoryManager
            self.memory_manager = memory_manager or UnifiedMemoryManager()
            print("[CentralBrain] Memory manager initialized")
        except Exception as e:
            print(f"[CentralBrain] Failed to initialize memory manager: {e}")
            self.memory_manager = None

        try:
            from knowledge.knowledge_service import KnowledgeService
            self.knowledge_service = knowledge_service or KnowledgeService()
            print("[CentralBrain] Knowledge service initialized")
        except Exception as e:
            print(f"[CentralBrain] Failed to initialize knowledge service: {e}")
            self.knowledge_service = None

        # Initialize Stage C components
        try:
            from skills.skill_registry import SkillRegistry
            self.skill_registry = skill_registry or SkillRegistry()
            print("[CentralBrain] Skill registry initialized")
        except Exception as e:
            print(f"[CentralBrain] Failed to initialize skill registry: {e}")
            self.skill_registry = None

        try:
            from agents.agent_registry import AgentRegistry
            self.agent_registry = agent_registry or AgentRegistry()
            print("[CentralBrain] Agent registry initialized")
        except Exception as e:
            print(f"[CentralBrain] Failed to initialize agent registry: {e}")
            self.agent_registry = None

        try:
            from task_engine import TaskExecutionEngine
            self.task_engine = task_engine or TaskExecutionEngine()
            print("[CentralBrain] Task engine initialized")
        except Exception as e:
            print(f"[CentralBrain] Failed to initialize task engine: {e}")
            self.task_engine = None

        try:
            from security.tool_permission_registry import ToolPermissionRegistry
            self.permission_registry = permission_registry or ToolPermissionRegistry()
            print("[CentralBrain] Permission registry initialized")
        except Exception as e:
            print(f"[CentralBrain] Failed to initialize permission registry: {e}")
            self.permission_registry = None

        try:
            from security.audit_logger import AuditLogger
            self.audit_logger = AuditLogger()
            print("[CentralBrain] Audit logger initialized")
        except Exception as e:
            print(f"[CentralBrain] Failed to initialize audit logger: {e}")
            self.audit_logger = None

        try:
            from native_model_loader import NativeModelLoader
            self.native_model_loader = NativeModelLoader()
            print("[CentralBrain] Native model loader initialized")
        except Exception as e:
            print(f"[CentralBrain] Failed to initialize native model loader: {e}")
            self.native_model_loader = None

    def execute_native_inference(self, model_id: str, input_text: str, max_new_tokens: int = 64) -> Dict[str, Any]:
        """
        Execute native model inference with proper provenance tracking.

        Args:
            model_id: Model identifier from model registry
            input_text: Input text for generation
            max_new_tokens: Maximum tokens to generate

        Returns:
            Dictionary with output, provenance, and status
        """
        if not self.native_model_loader:
            return {
                "output": "",
                "error": "Native model loader not initialized",
                "provenance": "FAILED",
                "status": "loader_not_available"
            }

        try:
            result = self.native_model_loader.execute_inference(model_id, input_text, max_new_tokens)
            return result
        except Exception as e:
            return {
                "output": "",
                "error": str(e),
                "provenance": "FAILED",
                "status": "inference_exception"
            }

    def understand_message(self, message: str, context: ConversationContext) -> Dict[str, Any]:
        """
        Understand user message and extract key information.
        
        Returns:
            Dictionary with language, intent, complexity, and task type
        """
        # Language detection
        language = self._detect_language(message)
        
        # Intent classification
        intent = self._classify_intent(message, language)
        
        # Complexity analysis
        complexity = self._analyze_complexity(message, intent)
        
        return {
            "language": language,
            "intent": intent,
            "complexity": complexity,
            "task_type": self._determine_task_type(intent, complexity)
        }

    def plan_task(self, message: str, context: ConversationContext) -> TaskPlan:
        """
        Decompose user message into executable task plan.
        
        Returns:
            TaskPlan with steps, required capabilities, and execution strategy
        """
        understanding = self.understand_message(message, context)
        
        # Determine if single-step or multi-step
        if understanding["complexity"] == "simple":
            return self._create_single_step_plan(message, understanding)
        else:
            return self._create_multi_step_plan(message, understanding, context)

    def select_model(self, capability: str, constraints: Dict[str, Any]) -> Optional[str]:
        """
        Select best model for given capability and constraints.

        Returns:
            Model ID or None if no suitable model available
        """
        if not self.model_registry:
            return None

        # Use existing registry's model definitions
        suitable_models = []
        for model_id, model_def in self.model_registry._models.items():
            # Check if model is validated
            if model_def.get("runtime_status") != "validated":
                try:
                    ok, _ = self.model_registry.validate(model_id)
                    if not ok:
                        continue
                except:
                    continue

            # Check capability
            model_status = model_def.get("status", "")
            has_capability = False
            if capability == "general_purpose" and "primary" in model_status:
                has_capability = True
            elif capability == "reasoning" and "reasoning" in model_status:
                has_capability = True
            elif capability == "math" and "math" in model_status:
                has_capability = True
            elif capability == "knowledge" and "knowledge" in model_status:
                has_capability = True
            elif capability == "text_generation":
                has_capability = True

            if has_capability:
                suitable_models.append({
                    "model_id": model_id,
                    **model_def
                })

        if not suitable_models:
            return None

        # Apply constraints (resource, language, etc.)
        filtered_models = self._apply_constraints(suitable_models, constraints)

        if not filtered_models:
            return None

        # Select best model based on size (larger = more capable for now)
        return self._select_best_model(filtered_models)

    def load_model(self, model_id: str) -> Optional[Any]:
        """
        Load model by ID using the existing registry loader.

        Returns:
            Loaded model engine or None if loading fails
        """
        if not self.model_registry:
            print(f"[CentralBrain] No registry available for loading")
            return None

        try:
            engine = self.model_registry.load(model_id, device=self.device)
            print(f"[CentralBrain] Loaded model {model_id} on {self.device}")
            return engine
        except Exception as e:
            print(f"[CentralBrain] Failed to load model {model_id}: {e}")
            return None

    def generate_response(self, model_id: str, prompt: str, max_new_tokens: int = 128,
                          temperature: float = 0.7, do_sample: bool = True) -> Tuple[str, Dict]:
        """
        Generate response using specified model.

        Returns:
            Tuple of (response_text, provenance_dict)
        """
        if not self.model_registry:
            return "", {"error": "No registry available"}

        try:
            text, provenance = self.model_registry.generate(
                model_id, prompt,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                do_sample=do_sample
            )
            return text, provenance
        except Exception as e:
            print(f"[CentralBrain] Generation failed for {model_id}: {e}")
            return "", {"error": str(e)}

    def execute_plan(self, plan: TaskPlan, context: ConversationContext) -> ExecutionResult:
        """
        Execute task plan with model coordination, memory, knowledge, skills, and agents.

        Returns:
            ExecutionResult with synthesized response and full provenance
        """
        # Retrieve memory for context
        if self.memory_manager and context.user_id:
            self._retrieve_memory_context(context)

        # Retrieve knowledge if relevant
        if self.knowledge_service and context.user_id:
            self._retrieve_knowledge_context(context)

        # Skill/agent execution for tasks with skills
        if self.skill_registry and len(plan.steps) >= 1:
            return self._execute_with_skills(plan, context)

        if plan.execution_strategy == "sequential":
            return self._execute_sequential(plan, context)
        elif plan.execution_strategy == "parallel":
            return self._execute_parallel(plan, context)
        else:
            return self._execute_conditional(plan, context)

    def _execute_with_skills(self, plan: TaskPlan, context: ConversationContext) -> ExecutionResult:
        """Execute using skills and agents for complex tasks"""
        account_id = context.user_id

        # Task classification (deterministic keyword-based)
        message_lower = plan.user_message.lower()
        
        # Determine task type
        task_type = "conversation"
        requires_agent = False
        selected_agent = None
        
        if any(kw in message_lower for kw in ["summarize", "summary"]):
            task_type = "summarization"
        elif any(kw in message_lower for kw in ["translate", "translation"]):
            task_type = "translation"
        elif any(kw in message_lower for kw in ["calculate", "math", "compute"]):
            task_type = "mathematics"
        elif any(kw in message_lower for kw in ["code", "function", "program", "debug"]):
            task_type = "programming"
            requires_agent = True
            selected_agent = "programming"
        elif any(kw in message_lower for kw in ["search", "find", "research"]):
            task_type = "file_search"
            requires_agent = True
            selected_agent = "research"
        elif any(kw in message_lower for kw in ["plan", "organize", "schedule"]):
            task_type = "planning"
            requires_agent = True
            selected_agent = "planning"
        elif any(kw in message_lower for kw in ["reason", "logic", "analyze"]):
            task_type = "reasoning"
            requires_agent = True
            selected_agent = "reasoning"
        elif any(kw in message_lower for kw in ["data", "statistics"]):
            task_type = "mathematics"
            requires_agent = True
            selected_agent = "mathematics"
        elif any(kw in message_lower for kw in ["document", "report", "write"]):
            task_type = "document_generation"
            requires_agent = True
            selected_agent = "document"
        elif any(kw in message_lower for kw in ["language", "detect"]):
            task_type = "language_detection"
        elif any(kw in message_lower for kw in ["knowledge", "retrieve"]):
            task_type = "knowledge_retrieval"

        # If agent required, execute via agent registry
        if requires_agent and selected_agent and self.agent_registry:
            # Permission check
            if self.permission_registry:
                permitted = self.permission_registry.check_permission(account_id, selected_agent, selected_agent)
                if self.audit_logger:
                    self.audit_logger.log_permission_check(account_id, selected_agent, selected_agent, permitted, plan.plan_id)
                if not permitted:
                    return ExecutionResult(
                        success=False,
                        response="Permission denied: agent not authorized",
                        trace=ExecutionTrace(
                            trace_id=str(uuid.uuid4()),
                            request_id=plan.plan_id,
                            model_id="none",
                            checkpoint_sha256="",
                            tokenizer_id="",
                            execution_type=ExecutionType.RETRIEVAL,
                            start_time=0,
                            end_time=0,
                            latency_ms=0,
                            input_tokens=0,
                            output_tokens=0,
                            raw_output="Permission denied",
                            validation_result="failed",
                            final_output="Permission denied"
                        )
                    )
            try:
                agent_result = self.agent_registry.execute_agent(selected_agent, account_id, {"task": plan.user_message}, {})
                if self.audit_logger:
                    self.audit_logger.log_agent_execution(account_id, selected_agent, agent_result.status.value == "completed", plan.plan_id)
                return ExecutionResult(
                    success=agent_result.status.value == "completed",
                    response=str(agent_result.output),
                    trace=ExecutionTrace(
                        trace_id=str(uuid.uuid4()),
                        request_id=plan.plan_id,
                        model_id="agent",
                        checkpoint_sha256="",
                        tokenizer_id="",
                        execution_type=ExecutionType.RETRIEVAL,
                        start_time=0,
                        end_time=0,
                        latency_ms=agent_result.execution_duration_ms,
                        input_tokens=0,
                        output_tokens=0,
                        raw_output=str(agent_result.output),
                        validation_result="not_validated",
                        final_output=str(agent_result.output)
                    )
                )
            except Exception as e:
                print(f"[CentralBrain] Agent execution error: {e}")
                # Fall through to skill execution

        # Extended capability mapping
        skill_mapping = {
            "summarization": "summarization",
            "language_detection": "language_detection",
            "translation": "translation",
            "knowledge_retrieval": "knowledge_retrieval",
            "mathematics": "mathematics",
            "code_analysis": "code_analysis",
            "reasoning": "reasoning",
            "planning": "planning",
            "file_search": "file_search",
            "code_generation": "code_generation",
            "document_generation": "document_generation",
            "text_analysis": "text_analysis",
            "writing": "writing",
            "file_inspection": "file_inspection"
        }

        # Simple routing: use skills for 1-step tasks, agents for multi-step
        if len(plan.steps) == 1:
            skill_id = skill_mapping.get(task_type, "conversation")
            
            if skill_id and self.skill_registry:
                # Permission check for skill
                if self.permission_registry:
                    permitted = self.permission_registry.check_permission(account_id, skill_id, "*")
                    if self.audit_logger:
                        self.audit_logger.log_permission_check(account_id, skill_id, "*", permitted, plan.plan_id)
                    if not permitted:
                        print(f"[CentralBrain] Permission denied for skill: {skill_id}")
                        return ExecutionResult(
                            success=False,
                            response="Permission denied: skill not authorized",
                            trace=ExecutionTrace(
                                trace_id=str(uuid.uuid4()),
                                request_id=plan.plan_id,
                                model_id="none",
                                checkpoint_sha256="",
                                tokenizer_id="",
                                execution_type=ExecutionType.RETRIEVAL,
                                start_time=0,
                                end_time=0,
                                latency_ms=0,
                                input_tokens=0,
                                output_tokens=0,
                                raw_output="Permission denied",
                                validation_result="failed",
                                final_output="Permission denied"
                            )
                        )
                try:
                    # Map capability to input field name
                    input_field = "text" if skill_id in ["summarization", "translation"] else "content"
                    if skill_id == "file_search":
                        input_field = "path"

                    # For conversation, try native model first
                    if skill_id == "conversation" and self.native_model_loader:
                        print(f"[CentralBrain] Attempting native model inference for conversation")
                        _step = plan.steps[0] if plan.steps else None
                        _selected_model = (
                            _step.get("model_id") if isinstance(_step, dict)
                            else getattr(_step, "model_id", None)
                        )
                        native_result = self.execute_native_inference(
                            _selected_model or "nexus-core-01",
                            plan.user_message,
                            max_new_tokens=64,
                        )
                        if native_result.get("status") == "success" and native_result.get("output"):
                            print(f"[CentralBrain] Native inference successful: {native_result.get('output')[:50]}...")
                            if self.audit_logger:
                                self.audit_logger.log_skill_execution(account_id, skill_id, True, plan.plan_id)
                            return ExecutionResult(
                                success=True,
                                response=native_result.get("output"),
                                trace=ExecutionTrace(
                                    trace_id=str(uuid.uuid4()),
                                    request_id=plan.plan_id,
                                    model_id=native_result.get("model_id"),
                                    checkpoint_sha256="",
                                    tokenizer_id="",
                                    execution_type=ExecutionType.NEURAL,
                                    start_time=0,
                                    end_time=0,
                                    latency_ms=0,
                                    input_tokens=0,
                                    output_tokens=0,
                                    raw_output=native_result.get("output"),
                                    validation_result="not_validated",
                                    final_output=native_result.get("output")
                                )
                            )
                        else:
                            print(f"[CentralBrain] Native inference failed: {native_result.get('error', 'unknown')}")
                            # NO CANNED FALLBACK: a failed native generation is
                            # reported as failure. Returning skill text here would
                            # substitute non-model prose for a model answer.
                            return ExecutionResult(
                                success=False,
                                response="",
                                trace=ExecutionTrace(
                                    trace_id=str(uuid.uuid4()),
                                    request_id=plan.plan_id,
                                    model_id=native_result.get("model_id") or "none",
                                    checkpoint_sha256="",
                                    tokenizer_id="",
                                    execution_type=ExecutionType.NEURAL,
                                    start_time=0,
                                    end_time=0,
                                    latency_ms=0,
                                    input_tokens=0,
                                    output_tokens=0,
                                    raw_output="",
                                    validation_result="failed",
                                    final_output=""
                                ),
                                error={
                                    "code": "NATIVE_GENERATION_FAILED",
                                    "detail": native_result.get("error") or "native model produced no output"
                                }
                            )

                    result = self.skill_registry.execute_skill(skill_id, account_id, {input_field: plan.user_message}, {})
                    if self.audit_logger:
                        self.audit_logger.log_skill_execution(account_id, skill_id, result.status.value == "completed", plan.plan_id)
                    return ExecutionResult(
                        success=result.status.value == "completed",
                        response=str(result.output),
                        trace=ExecutionTrace(
                            trace_id=str(uuid.uuid4()),
                            request_id=plan.plan_id,
                            model_id="skill",
                            checkpoint_sha256="",
                            tokenizer_id="",
                            execution_type=ExecutionType.RETRIEVAL,
                            start_time=0,
                            end_time=0,
                            latency_ms=result.execution_duration_ms,
                            input_tokens=0,
                            output_tokens=0,
                            raw_output=str(result.output),
                            validation_result="not_validated",
                            final_output=str(result.output)
                        )
                    )
                except Exception as e:
                    print(f"[CentralBrain] Skill execution error: {e}")
                    # Fall through to sequential execution

        # Fallback to sequential execution for multi-step
        return self._execute_sequential(plan, context)

    def _retrieve_memory_context(self, context: ConversationContext):
        """Retrieve relevant memory for context"""
        try:
            # Retrieve user preferences
            if self.memory_manager.user:
                theme = self.memory_manager.user.retrieve_user_preference(context.user_id, "theme")
                if theme:
                    context.memory["user_theme"] = theme

            # Retrieve conversation context
            if self.memory_manager.conversation:
                conv_ctx = self.memory_manager.conversation.retrieve_conversation_context(
                    context.user_id, context.conversation_id
                )
                if conv_ctx:
                    context.memory["conversation_context"] = conv_ctx

            print(f"[CentralBrain] Retrieved memory context for {context.user_id}")
        except Exception as e:
            print(f"[CentralBrain] Error retrieving memory: {e}")

    def _retrieve_knowledge_context(self, context: ConversationContext):
        """Retrieve relevant knowledge for context"""
        try:
            # Search knowledge base for relevant information
            last_message = context.message_history[-1].get("content", "") if context.message_history else ""
            results = self.knowledge_service.search_knowledge(context.user_id, last_message, limit=3)
            if results:
                context.memory["knowledge_context"] = results
                print(f"[CentralBrain] Retrieved {len(results)} knowledge items")
        except Exception as e:
            print(f"[CentralBrain] Error retrieving knowledge: {e}")

    def _detect_language(self, message: str) -> str:
        """Detect language of message"""
        # Bengali script detection
        bengali_chars = set(message) & set("অআইঈউঊঋঌএঐওঔকখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহ")
        if bengali_chars:
            return "bengali"
        
        # Banglish detection (Latin script with Bengali phonetics)
        # This is simplified - real implementation would be more sophisticated
        if any(word in message.lower() for word in ["tumi", "ami", "kemon", "ache", "bhai"]):
            return "banglish"
        
        return "english"

    def _classify_intent(self, message: str, language: str) -> str:
        """Classify user intent"""
        message_lower = message.lower()
        
        # Math detection
        if any(word in message_lower for word in ["calculate", "solve", "math", "equation", "plus", "minus"]):
            return "math"
        
        # Coding detection
        if any(word in message_lower for word in ["code", "function", "python", "javascript", "program"]):
            return "coding"
        
        # Greeting detection
        if any(word in message_lower for word in ["hello", "hi", "hey", "assalamu", "namaste"]):
            return "greeting"
        
        # Reasoning detection
        if any(word in message_lower for word in ["why", "how", "explain", "reason", "compare"]):
            return "reasoning"
        
        return "conversation"

    def _analyze_complexity(self, message: str, intent: str) -> str:
        """Analyze complexity of task"""
        if intent in ["greeting", "math"]:
            return "simple"
        elif len(message) < 50:
            return "simple"
        elif len(message) < 150:
            return "medium"
        else:
            return "complex"

    def _determine_task_type(self, intent: str, complexity: str) -> str:
        """Determine task type"""
        if intent == "math":
            return "tool_execution"
        elif complexity == "simple":
            return "single_model"
        else:
            return "multi_model"

    def _create_single_step_plan(self, message: str, understanding: Dict[str, Any]) -> TaskPlan:
        """Create single-step task plan"""
        return TaskPlan(
            plan_id="single",
            user_message=message,
            steps=[
                TaskStep(
                    step_id=1,
                    description="Generate response",
                    capability_required=understanding["intent"],
                    model_id=None  # Will be selected during execution
                )
            ],
            execution_strategy="sequential"
        )

    def _create_multi_step_plan(self, message: str, understanding: Dict[str, Any], context: ConversationContext) -> TaskPlan:
        """Create multi-step task plan"""
        # Simplified multi-step planning
        # Real implementation would be more sophisticated
        return TaskPlan(
            plan_id="multi",
            user_message=message,
            steps=[
                TaskStep(
                    step_id=1,
                    description="Analyze request",
                    capability_required="reasoning",
                    model_id=None
                ),
                TaskStep(
                    step_id=2,
                    description="Generate response",
                    capability_required=understanding["intent"],
                    model_id=None,
                    depends_on=[1]
                )
            ],
            execution_strategy="sequential"
        )

    def _apply_constraints(self, models: List[Dict], constraints: Dict[str, Any]) -> List[Dict]:
        """Apply constraints to model selection"""
        filtered = models

        # Language constraint
        if "language" in constraints:
            lang = constraints["language"]
            # Normalize language codes
            lang_map = {"en": "en", "english": "en", "bn": "bn", "bengali": "bn", "banglish": "banglish"}
            lang_norm = lang_map.get(lang.lower(), lang)
            filtered = [m for m in filtered if lang_norm in m.get("languages", [])]

        # Resource constraint
        if "max_ram_mb" in constraints:
            filtered = [m for m in filtered if m.get("ram_mb_est", float('inf')) <= constraints["max_ram_mb"]]

        return filtered

    def _select_best_model(self, models: List[Dict]) -> Optional[str]:
        """Select best model from filtered list"""
        if not models:
            return None

        # Select model with most parameters (proxy for capability)
        best_model = max(models, key=lambda m: m.get("expected_params", 0))
        return best_model.get("model_id")

    def _execute_sequential(self, plan: TaskPlan, context: ConversationContext) -> ExecutionResult:
        """Execute task plan sequentially"""
        start_time = time.time()
        trace_id = str(uuid.uuid4())
        accumulated_output = []
        collaboration_results = []

        try:
            for step in plan.steps:
                # Select model for this step
                model_id = step.model_id
                if not model_id:
                    model_id = self.select_model(
                        step.capability_required,
                        {"language": context.language}
                    )

                if not model_id:
                    raise Exception(f"No model available for capability: {step.capability_required}")

                # Generate response
                prompt = plan.user_message if step.step_id == 1 else " ".join(accumulated_output)
                response, provenance = self.generate_response(
                    model_id,
                    prompt,
                    max_new_tokens=128,
                    temperature=0.7
                )

                if not response:
                    raise Exception(f"Generation failed for model {model_id}")

                accumulated_output.append(response)
                collaboration_results.append({
                    "step_id": step.step_id,
                    "model_id": model_id,
                    "response": response,
                    "provenance": provenance
                })

            # Create execution trace
            final_output = " ".join(accumulated_output)
            end_time = time.time()

            trace = ExecutionTrace(
                trace_id=trace_id,
                request_id=plan.plan_id,
                model_id=collaboration_results[-1]["model_id"],
                checkpoint_sha256=collaboration_results[-1]["provenance"].get("checkpoint_sha256", ""),
                tokenizer_id=collaboration_results[-1]["provenance"].get("tokenizer_id", ""),
                execution_type=ExecutionType.NEURAL,
                start_time=start_time,
                end_time=end_time,
                latency_ms=(end_time - start_time) * 1000,
                input_tokens=collaboration_results[-1]["provenance"].get("input_tokens", 0),
                output_tokens=collaboration_results[-1]["provenance"].get("output_tokens", 0),
                raw_output=final_output,
                validation_result="accepted",
                final_output=final_output,
                metadata={"steps_executed": len(plan.steps)}
            )

            return ExecutionResult(
                success=True,
                response=final_output,
                trace=trace,
                model_collaboration=collaboration_results
            )

        except Exception as e:
            end_time = time.time()
            trace = ExecutionTrace(
                trace_id=trace_id,
                request_id=plan.plan_id,
                model_id="",
                checkpoint_sha256="",
                tokenizer_id="",
                execution_type=ExecutionType.GENERATION_ERROR,
                start_time=start_time,
                end_time=end_time,
                latency_ms=(end_time - start_time) * 1000,
                input_tokens=0,
                output_tokens=0,
                raw_output="",
                validation_result="failed",
                final_output="",
                metadata={"error": str(e)}
            )

            return ExecutionResult(
                success=False,
                response="",
                trace=trace,
                error={"code": "EXECUTION_ERROR", "message": str(e)}
            )

    def _execute_parallel(self, plan: TaskPlan, context: ConversationContext) -> ExecutionResult:
        """Execute task plan in parallel"""
        # Placeholder - real implementation would coordinate parallel model execution
        return ExecutionResult(
            success=False,
            response="",
            trace=None,
            error={"code": "NOT_IMPLEMENTED", "message": "Parallel execution not yet implemented"}
        )

    def _execute_conditional(self, plan: TaskPlan, context: ConversationContext) -> ExecutionResult:
        """Execute task plan with conditional logic"""
        # Placeholder - real implementation would coordinate conditional execution
        return ExecutionResult(
            success=False,
            response="",
            trace=None,
            error={"code": "NOT_IMPLEMENTED", "message": "Conditional execution not yet implemented"}
        )
