"""
NexusAI Health Monitoring
Monitors model health, performance, and system resources

Creator: Hasibul Only
"""
import os
import sys
import time
import psutil
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime, timezone
from collections import deque

AI_CORE = os.path.dirname(os.path.abspath(__file__))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

ML_SERVICE_PATH = os.path.join(AI_CORE, "ml-service")
if ML_SERVICE_PATH not in sys.path:
    sys.path.insert(0, ML_SERVICE_PATH)


@dataclass
class HealthMetric:
    """Single health metric point"""
    timestamp: float
    value: float
    label: str


@dataclass
class ModelHealthStatus:
    """Health status for a single model"""
    model_id: str
    is_loaded: bool
    load_time: Optional[float] = None
    last_used: Optional[float] = None
    error_count: int = 0
    last_error: Optional[str] = None
    avg_latency_ms: float = 0.0
    avg_memory_mb: float = 0.0
    request_count: int = 0
    success_rate: float = 1.0
    metrics: Dict[str, deque] = field(default_factory=lambda: {})


class HealthMonitor:
    """Monitors system and model health"""

    def __init__(self, max_history: int = 100):
        self.max_history = max_history
        self.model_health: Dict[str, ModelHealthStatus] = {}
        self.system_metrics: Dict[str, deque] = {
            "cpu_percent": deque(maxlen=max_history),
            "memory_percent": deque(maxlen=max_history),
            "memory_mb": deque(maxlen=max_history),
        }
        self.start_time = time.time()

    def register_model(self, model_id: str):
        """Register a model for health monitoring"""
        if model_id not in self.model_health:
            self.model_health[model_id] = ModelHealthStatus(
                model_id=model_id,
                is_loaded=False
            )

    def record_model_load(self, model_id: str, load_time: float, success: bool):
        """Record model load event"""
        if model_id not in self.model_health:
            self.register_model(model_id)

        status = self.model_health[model_id]
        status.is_loaded = success
        status.load_time = load_time if success else None

        if not success:
            status.error_count += 1
            status.last_error = "load_failed"

    def record_inference(self, model_id: str, latency_ms: float, memory_mb: float,
                        success: bool, error: Optional[str] = None):
        """Record inference event"""
        if model_id not in self.model_health:
            self.register_model(model_id)

        status = self.model_health[model_id]
        status.last_used = time.time()
        status.request_count += 1

        if success:
            # Update moving averages
            n = status.request_count
            status.avg_latency_ms = (status.avg_latency_ms * (n - 1) + latency_ms) / n
            status.avg_memory_mb = (status.avg_memory_mb * (n - 1) + memory_mb) / n
            status.success_rate = (status.success_rate * (n - 1) + 1.0) / n
        else:
            status.error_count += 1
            status.last_error = error
            status.success_rate = (status.success_rate * (n - 1) + 0.0) / n

        # Store in metrics history
        if "latency_ms" not in status.metrics:
            status.metrics["latency_ms"] = deque(maxlen=self.max_history)
            status.metrics["memory_mb"] = deque(maxlen=self.max_history)

        status.metrics["latency_ms"].append(latency_ms)
        status.metrics["memory_mb"].append(memory_mb)

    def record_system_metrics(self):
        """Record current system metrics"""
        self.system_metrics["cpu_percent"].append(psutil.cpu_percent())
        mem = psutil.virtual_memory()
        self.system_metrics["memory_percent"].append(mem.percent)
        self.system_metrics["memory_mb"].append(mem.used / (1024 * 1024))

    def get_model_health(self, model_id: str) -> Optional[ModelHealthStatus]:
        """Get health status for a model"""
        return self.model_health.get(model_id)

    def get_system_health(self) -> Dict:
        """Get current system health"""
        return {
            "uptime_seconds": time.time() - self.start_time,
            "cpu_percent": self.system_metrics["cpu_percent"][-1] if self.system_metrics["cpu_percent"] else 0,
            "memory_percent": self.system_metrics["memory_percent"][-1] if self.system_metrics["memory_percent"] else 0,
            "memory_mb": self.system_metrics["memory_mb"][-1] if self.system_metrics["memory_mb"] else 0,
        }

    def get_health_report(self) -> Dict:
        """Generate comprehensive health report"""
        self.record_system_metrics()

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "uptime_seconds": time.time() - self.start_time,
            "system": self.get_system_health(),
            "models": {
                model_id: {
                    "is_loaded": status.is_loaded,
                    "load_time": status.load_time,
                    "last_used": status.last_used,
                    "error_count": status.error_count,
                    "last_error": status.last_error,
                    "avg_latency_ms": status.avg_latency_ms,
                    "avg_memory_mb": status.avg_memory_mb,
                    "request_count": status.request_count,
                    "success_rate": status.success_rate,
                }
                for model_id, status in self.model_health.items()
            }
        }


class ProvenanceTracker:
    """Tracks inference provenance"""

    def __init__(self):
        self.traces: Dict[str, Dict] = {}

    def record_inference(self, request_id: str, model_id: str, prompt: str,
                        response: str, checkpoint_sha256: str, tokenizer_id: str,
                        input_tokens: int, output_tokens: int, latency_ms: float,
                        device: str, parameters: Dict):
        """Record inference provenance"""
        import hashlib

        self.traces[request_id] = {
            "request_id": request_id,
            "model_id": model_id,
            "checkpoint_sha256": checkpoint_sha256,
            "tokenizer_id": tokenizer_id,
            "input_text_hash": hashlib.sha256(prompt.encode()).hexdigest(),
            "output_text_hash": hashlib.sha256(response.encode()).hexdigest(),
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "generation_parameters": parameters,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "latency_ms": latency_ms,
            "device": device,
        }

    def get_trace(self, request_id: str) -> Optional[Dict]:
        """Get trace by request ID"""
        return self.traces.get(request_id)

    def get_model_traces(self, model_id: str) -> List[Dict]:
        """Get all traces for a model"""
        return [trace for trace in self.traces.values() if trace["model_id"] == model_id]


if __name__ == "__main__":
    print("=" * 60)
    print("Health Monitor Test")
    print("=" * 60)

    monitor = HealthMonitor()
    provenance = ProvenanceTracker()

    # Register models
    monitor.register_model("nexus-core-01")
    monitor.register_model("nexus-core-02")

    # Simulate model load
    monitor.record_model_load("nexus-core-01", load_time=0.5, success=True)
    monitor.record_model_load("nexus-core-02", load_time=0.3, success=True)

    # Simulate inferences
    for i in range(5):
        monitor.record_inference("nexus-core-01", latency_ms=100 + i*10, memory_mb=500, success=True)
        monitor.record_inference("nexus-core-02", latency_ms=80 + i*5, memory_mb=400, success=True)

    # Record provenance
    provenance.record_inference(
        request_id="req-001",
        model_id="nexus-core-01",
        prompt="Hello",
        response="Hi there!",
        checkpoint_sha256="abc123",
        tokenizer_id="sp_bpe_8k",
        input_tokens=2,
        output_tokens=3,
        latency_ms=100,
        device="cpu",
        parameters={"temperature": 0.7}
    )

    # Print health report
    report = monitor.get_health_report()
    print("\nHealth Report:")
    print(f"  Uptime: {report['uptime_seconds']:.1f}s")
    print(f"  CPU: {report['system']['cpu_percent']}%")
    print(f"  Memory: {report['system']['memory_percent']}%")

    print("\nModel Health:")
    for model_id, health in report["models"].items():
        print(f"  {model_id}:")
        print(f"    Loaded: {health['is_loaded']}")
        print(f"    Requests: {health['request_count']}")
        print(f"    Success Rate: {health['success_rate']:.2%}")
        print(f"    Avg Latency: {health['avg_latency_ms']:.1f}ms")

    print("\nProvenance Trace:")
    trace = provenance.get_trace("req-001")
    if trace:
        print(f"  Request ID: {trace['request_id']}")
        print(f"  Model: {trace['model_id']}")
        print(f"  Latency: {trace['latency_ms']}ms")
        print(f"  Device: {trace['device']}")

    print("\n" + "=" * 60)
