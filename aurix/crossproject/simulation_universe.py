"""Massive-Scale Pre-Execution Simulation Universe for Milestone 32.

Executes distributed in-memory virtual multi-service topologies, simulating interconnected
services, asynchronous message queues, chaos fault injections (latency, partitions),
and end-to-end transactional workflows prior to deployment.
"""

from dataclasses import dataclass, field
from enum import Enum
import time
import uuid
from typing import Any, Callable, Dict, List, Optional, Tuple


class ServiceState(str, Enum):
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    PARTITIONED = "PARTITIONED"
    DOWN = "DOWN"


class ChaosFaultType(str, Enum):
    LATENCY_SPIKE = "LATENCY_SPIKE"
    NETWORK_PARTITION = "NETWORK_PARTITION"
    INTERNAL_ERROR = "INTERNAL_ERROR"
    PAYLOAD_CORRUPTION = "PAYLOAD_CORRUPTION"


@dataclass
class SimulatedTransactionTrace:
    trace_id: str
    source_service: str
    target_service: str
    operation: str
    payload: Dict[str, Any]
    response: Any
    latency_ms: float
    success: bool
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "trace_id": self.trace_id,
            "source_service": self.source_service,
            "target_service": self.target_service,
            "operation": self.operation,
            "payload": self.payload,
            "response": self.response,
            "latency_ms": round(self.latency_ms, 3),
            "success": self.success,
            "error": self.error,
        }


@dataclass
class SimulationUniverseReport:
    universe_id: str
    simulated_services_count: int
    total_transactions: int
    successful_transactions: int
    failed_transactions: int
    overall_success_rate: float
    average_latency_ms: float
    dlq_messages_count: int
    invariants_verified: bool
    traces: List[SimulatedTransactionTrace] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "universe_id": self.universe_id,
            "simulated_services_count": self.simulated_services_count,
            "total_transactions": self.total_transactions,
            "successful_transactions": self.successful_transactions,
            "failed_transactions": self.failed_transactions,
            "overall_success_rate": round(self.overall_success_rate, 4),
            "average_latency_ms": round(self.average_latency_ms, 2),
            "dlq_messages_count": self.dlq_messages_count,
            "invariants_verified": self.invariants_verified,
            "traces_count": len(self.traces),
            "sample_traces": [t.to_dict() for t in self.traces[:5]],
        }


class SimulatedServiceNode:
    """Represents a virtualized microservice inside the simulation universe."""

    def __init__(self, service_name: str, repo_name: str) -> None:
        self.service_name = service_name
        self.repo_name = repo_name
        self.state = ServiceState.HEALTHY
        self.active_faults: Dict[ChaosFaultType, Any] = {}
        self.handlers: Dict[str, Callable[[Dict[str, Any]], Any]] = {}
        self.database_state: Dict[str, Any] = {}

    def register_endpoint(self, path: str, handler: Callable[[Dict[str, Any]], Any]) -> None:
        self.handlers[path] = handler

    def handle_request(self, path: str, payload: Dict[str, Any]) -> Tuple[Any, float, Optional[str]]:
        """Handles request while simulating state, latency, and injected faults."""
        latency = 1.0  # Base 1ms latency

        if ChaosFaultType.NETWORK_PARTITION in self.active_faults:
            return None, latency, f"Network partition error: Connection refused to {self.service_name}"

        if ChaosFaultType.LATENCY_SPIKE in self.active_faults:
            latency += float(self.active_faults[ChaosFaultType.LATENCY_SPIKE])

        if ChaosFaultType.INTERNAL_ERROR in self.active_faults:
            return None, latency, f"HTTP 500 Internal Server Error in {self.service_name}"

        handler = self.handlers.get(path)
        if not handler:
            return None, latency, f"Endpoint {path} not found on {self.service_name}"

        try:
            res = handler(payload)
            return res, latency, None
        except Exception as e:
            return None, latency, f"Exception in handler: {str(e)}"


class SimulationUniverse:
    """Multi-service in-memory virtual world executing end-to-end distributed scenarios."""

    def __init__(self, universe_id: Optional[str] = None) -> None:
        self.universe_id = universe_id or f"univ-{uuid.uuid4().hex[:10]}"
        self.services: Dict[str, SimulatedServiceNode] = {}
        self.queues: Dict[str, List[Dict[str, Any]]] = {}
        self.dead_letter_queue: List[Dict[str, Any]] = []
        self.traces: List[SimulatedTransactionTrace] = []

    def provision_service(self, service_name: str, repo_name: str) -> SimulatedServiceNode:
        """Instantiates a simulated service node."""
        node = SimulatedServiceNode(service_name=service_name, repo_name=repo_name)
        self.services[service_name] = node
        return node

    def inject_fault(self, service_name: str, fault_type: ChaosFaultType, param: Any = True) -> None:
        """Injects a chaos fault into a simulated service."""
        if service_name in self.services:
            self.services[service_name].active_faults[fault_type] = param
            if fault_type == ChaosFaultType.NETWORK_PARTITION:
                self.services[service_name].state = ServiceState.PARTITIONED

    def clear_faults(self, service_name: str) -> None:
        """Clears all active faults on a service."""
        if service_name in self.services:
            self.services[service_name].active_faults.clear()
            self.services[service_name].state = ServiceState.HEALTHY

    def create_topic(self, topic_name: str) -> None:
        """Creates an in-memory message topic."""
        self.queues[topic_name] = []

    def publish_message(self, topic_name: str, message: Dict[str, Any]) -> None:
        """Publishes an event message to a simulated topic."""
        if topic_name not in self.queues:
            self.create_topic(topic_name)
        self.queues[topic_name].append(message)

    def route_transaction(
        self,
        source_service: str,
        target_service: str,
        path: str,
        payload: Dict[str, Any],
    ) -> SimulatedTransactionTrace:
        """Executes a simulated synchronous or RPC call between services."""
        trace_id = f"trc-{uuid.uuid4().hex[:10]}"

        if target_service not in self.services:
            trace = SimulatedTransactionTrace(
                trace_id=trace_id,
                source_service=source_service,
                target_service=target_service,
                operation=path,
                payload=payload,
                response=None,
                latency_ms=0.5,
                success=False,
                error=f"Service '{target_service}' does not exist in universe.",
            )
            self.traces.append(trace)
            return trace

        svc = self.services[target_service]
        resp, latency, err = svc.handle_request(path, payload)

        success = err is None
        if not success:
            # Route failure to dead-letter queue if configured
            self.dead_letter_queue.append(
                {"trace_id": trace_id, "target": target_service, "path": path, "payload": payload, "error": err}
            )

        trace = SimulatedTransactionTrace(
            trace_id=trace_id,
            source_service=source_service,
            target_service=target_service,
            operation=path,
            payload=payload,
            response=resp,
            latency_ms=latency,
            success=success,
            error=err,
        )
        self.traces.append(trace)
        return trace

    def generate_report(self) -> SimulationUniverseReport:
        """Evaluates invariant resilience and generates universe telemetry report."""
        total = len(self.traces)
        successful = sum(1 for t in self.traces if t.success)
        failed = total - successful
        rate = successful / max(1, total)
        avg_lat = sum(t.latency_ms for t in self.traces) / max(1, total)

        # Invariants: 100% success when no faults, or DLQ tracking is accurate
        invariants_verified = len(self.dead_letter_queue) == failed

        return SimulationUniverseReport(
            universe_id=self.universe_id,
            simulated_services_count=len(self.services),
            total_transactions=total,
            successful_transactions=successful,
            failed_transactions=failed,
            overall_success_rate=rate,
            average_latency_ms=avg_lat,
            dlq_messages_count=len(self.dead_letter_queue),
            invariants_verified=invariants_verified,
            traces=self.traces,
        )
