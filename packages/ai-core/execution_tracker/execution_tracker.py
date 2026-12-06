"""
NexusAI Execution Tracker - Provenance Tracking

Responsibilities:
- Record every execution step
- Track model outputs
- Measure latency
- Store provenance

Creator: Hasibul only
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
import time
import uuid


@dataclass
class ExecutionStep:
    """Single execution step"""
    step_id: str
    timestamp: float
    component: str  # model, tool, agent, etc.
    action: str
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    duration_ms: float = 0.0
    success: bool = True
    error: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionTrace:
    """Complete execution trace for a request"""
    trace_id: str
    request_id: str
    user_id: str
    start_time: float
    end_time: float
    total_duration_ms: float
    steps: List[ExecutionStep] = field(default_factory=list)
    final_response: str = ""
    final_model_id: Optional[str] = None
    final_checkpoint_sha256: Optional[str] = None
    execution_type: str = "neural"
    success: bool = True
    error: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class ExecutionTracker:
    """
    NexusAI Execution Tracker
    
    Tracks all execution steps for provenance and observability.
    """

    def __init__(self):
        self.active_traces: Dict[str, ExecutionTrace] = {}
        self.completed_traces: List[ExecutionTrace] = []

    def start_trace(self, request_id: str, user_id: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Start a new execution trace.
        
        Returns:
            trace_id
        """
        trace_id = str(uuid.uuid4())
        trace = ExecutionTrace(
            trace_id=trace_id,
            request_id=request_id,
            user_id=user_id,
            start_time=time.time(),
            end_time=0.0,
            total_duration_ms=0.0,
            metadata=metadata or {}
        )
        self.active_traces[trace_id] = trace
        return trace_id

    def end_trace(self, trace_id: str, final_response: str, success: bool = True, error: Optional[Dict[str, Any]] = None) -> Optional[ExecutionTrace]:
        """
        End an execution trace.
        
        Returns:
            Completed ExecutionTrace or None if trace_id not found
        """
        if trace_id not in self.active_traces:
            return None
        
        trace = self.active_traces[trace_id]
        trace.end_time = time.time()
        trace.total_duration_ms = (trace.end_time - trace.start_time) * 1000
        trace.final_response = final_response
        trace.success = success
        trace.error = error
        
        self.completed_traces.append(trace)
        del self.active_traces[trace_id]
        
        return trace

    def add_step(self, trace_id: str, component: str, action: str, input_data: Optional[Dict[str, Any]] = None, output_data: Optional[Dict[str, Any]] = None, success: bool = True, error: Optional[Dict[str, Any]] = None, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        Add an execution step to a trace.
        
        Returns:
            True if step added, False if trace_id not found
        """
        if trace_id not in self.active_traces:
            return False
        
        step = ExecutionStep(
            step_id=str(uuid.uuid4()),
            timestamp=time.time(),
            component=component,
            action=action,
            input_data=input_data,
            output_data=output_data,
            success=success,
            error=error,
            metadata=metadata or {}
        )
        
        self.active_traces[trace_id].steps.append(step)
        return True

    def get_trace(self, trace_id: str) -> Optional[ExecutionTrace]:
        """
        Get an execution trace by ID.
        
        Returns:
            ExecutionTrace or None if not found
        """
        if trace_id in self.active_traces:
            return self.active_traces[trace_id]
        
        for trace in self.completed_traces:
            if trace.trace_id == trace_id:
                return trace
        
        return None

    def get_user_traces(self, user_id: str) -> List[ExecutionTrace]:
        """
        Get all traces for a user.
        
        Returns:
            List of ExecutionTrace
        """
        return [t for t in self.completed_traces if t.user_id == user_id]

    def get_recent_traces(self, limit: int = 100) -> List[ExecutionTrace]:
        """
        Get recent completed traces.
        
        Returns:
            List of ExecutionTrace
        """
        return self.completed_traces[-limit:]

    def calculate_average_latency(self, trace_id: str) -> Optional[float]:
        """
        Calculate average step latency for a trace.
        
        Returns:
            Average latency in ms or None if trace not found
        """
        trace = self.get_trace(trace_id)
        if not trace or not trace.steps:
            return None
        
        total_step_duration = sum(step.duration_ms for step in trace.steps)
        return total_step_duration / len(trace.steps)

    def export_trace(self, trace_id: str) -> Optional[Dict[str, Any]]:
        """
        Export a trace as a dictionary.
        
        Returns:
            Dictionary representation or None if trace not found
        """
        trace = self.get_trace(trace_id)
        if not trace:
            return None
        
        return {
            "trace_id": trace.trace_id,
            "request_id": trace.request_id,
            "user_id": trace.user_id,
            "start_time": trace.start_time,
            "end_time": trace.end_time,
            "total_duration_ms": trace.total_duration_ms,
            "steps": [
                {
                    "step_id": step.step_id,
                    "timestamp": step.timestamp,
                    "component": step.component,
                    "action": step.action,
                    "input_data": step.input_data,
                    "output_data": step.output_data,
                    "duration_ms": step.duration_ms,
                    "success": step.success,
                    "error": step.error,
                    "metadata": step.metadata
                }
                for step in trace.steps
            ],
            "final_response": trace.final_response,
            "final_model_id": trace.final_model_id,
            "final_checkpoint_sha256": trace.final_checkpoint_sha256,
            "execution_type": trace.execution_type,
            "success": trace.success,
            "error": trace.error,
            "metadata": trace.metadata
        }
