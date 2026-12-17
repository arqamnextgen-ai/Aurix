"""Autonomous live application and API health monitor for AURIX.

Provides real-time health telemetry ingestion, synthetic canary probing,
latency p95 calculation, error rate evaluation, and automated anomaly classification.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import math
from typing import Any, Dict, List, Optional


class HealthStatus(str, Enum):
    """Overall operational status of monitored service."""
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    CRITICAL = "CRITICAL"
    OFFLINE = "OFFLINE"


class AnomalyType(str, Enum):
    """Categorized anomalies detected during continuous health monitoring."""
    LATENCY_SPIKE = "LATENCY_SPIKE"
    ERROR_RATE_SPIKE = "ERROR_RATE_SPIKE"
    STATUS_5XX = "STATUS_5XX"
    HEALTHCHECK_FAILED = "HEALTHCHECK_FAILED"
    MEMORY_PRESSURE = "MEMORY_PRESSURE"


@dataclass
class MetricReading:
    """Individual probe or ingested request telemetry metric."""
    endpoint: str
    status_code: int
    latency_ms: float
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    error_message: Optional[str] = None
    is_canary_probe: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "endpoint": self.endpoint,
            "status_code": self.status_code,
            "latency_ms": round(self.latency_ms, 2),
            "timestamp": self.timestamp,
            "error_message": self.error_message,
            "is_canary_probe": self.is_canary_probe,
        }


@dataclass
class ServiceHealthReport:
    """Aggregated health evaluation report for a service."""
    service_name: str
    status: HealthStatus
    p95_latency_ms: float
    avg_latency_ms: float
    error_rate: float
    total_requests: int
    failed_requests: int
    anomalies: List[Dict[str, Any]] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "service_name": self.service_name,
            "status": self.status.value,
            "p95_latency_ms": round(self.p95_latency_ms, 2),
            "avg_latency_ms": round(self.avg_latency_ms, 2),
            "error_rate": round(self.error_rate, 4),
            "total_requests": self.total_requests,
            "failed_requests": self.failed_requests,
            "anomalies": self.anomalies,
            "timestamp": self.timestamp,
        }


class LiveHealthMonitor:
    """Monitors live services and APIs, runs synthetic canary probes, and detects anomalies."""

    def __init__(
        self,
        latency_threshold_ms: float = 250.0,
        error_rate_threshold: float = 0.05,
        critical_error_rate_threshold: float = 0.20,
    ) -> None:
        self.latency_threshold_ms = latency_threshold_ms
        self.error_rate_threshold = error_rate_threshold
        self.critical_error_rate_threshold = critical_error_rate_threshold
        self._readings: Dict[str, List[MetricReading]] = {}

    def record_metric(
        self,
        service_name: str,
        endpoint: str,
        status_code: int,
        latency_ms: float,
        error_message: Optional[str] = None,
        is_canary_probe: bool = False,
    ) -> MetricReading:
        """Records a single telemetry reading for a service."""
        reading = MetricReading(
            endpoint=endpoint,
            status_code=status_code,
            latency_ms=latency_ms,
            error_message=error_message,
            is_canary_probe=is_canary_probe,
        )
        if service_name not in self._readings:
            self._readings[service_name] = []
        self._readings[service_name].append(reading)
        return reading

    def run_synthetic_canary_probe(
        self,
        service_name: str,
        endpoint: str,
        mock_response_status: int = 200,
        mock_latency_ms: float = 45.0,
        mock_error: Optional[str] = None,
    ) -> MetricReading:
        """Performs a synthetic canary health check probe."""
        return self.record_metric(
            service_name=service_name,
            endpoint=endpoint,
            status_code=mock_response_status,
            latency_ms=mock_latency_ms,
            error_message=mock_error,
            is_canary_probe=True,
        )

    def evaluate_health(self, service_name: str) -> ServiceHealthReport:
        """Computes statistical metrics and classifies operational health state."""
        readings = self._readings.get(service_name, [])
        if not readings:
            return ServiceHealthReport(
                service_name=service_name,
                status=HealthStatus.OFFLINE,
                p95_latency_ms=0.0,
                avg_latency_ms=0.0,
                error_rate=0.0,
                total_requests=0,
                failed_requests=0,
                anomalies=[{"type": "NO_TELEMETRY", "message": "No telemetry readings available"}],
            )

        total_count = len(readings)
        failed_count = sum(1 for r in readings if r.status_code >= 500 or (r.error_message is not None))
        error_rate = failed_count / total_count if total_count > 0 else 0.0

        latencies = sorted(r.latency_ms for r in readings)
        avg_latency = sum(latencies) / total_count if total_count > 0 else 0.0
        
        # Calculate p95 latency
        p95_idx = max(0, math.ceil(0.95 * total_count) - 1)
        p95_latency = latencies[p95_idx] if latencies else 0.0

        anomalies: List[Dict[str, Any]] = []

        if p95_latency > self.latency_threshold_ms:
            anomalies.append({
                "type": AnomalyType.LATENCY_SPIKE.value,
                "p95_latency_ms": round(p95_latency, 2),
                "threshold_ms": self.latency_threshold_ms,
                "message": f"P95 latency of {p95_latency:.1f}ms exceeds threshold of {self.latency_threshold_ms:.1f}ms",
            })

        if error_rate >= self.error_rate_threshold:
            anomalies.append({
                "type": AnomalyType.ERROR_RATE_SPIKE.value,
                "error_rate": round(error_rate, 4),
                "threshold": self.error_rate_threshold,
                "message": f"Error rate of {error_rate * 100:.1f}% exceeds threshold of {self.error_rate_threshold * 100:.1f}%",
            })

        for r in readings:
            if r.status_code >= 500:
                anomalies.append({
                    "type": AnomalyType.STATUS_5XX.value,
                    "endpoint": r.endpoint,
                    "status_code": r.status_code,
                    "error_message": r.error_message,
                    "timestamp": r.timestamp,
                })
                break

        # Determine health classification
        if error_rate >= self.critical_error_rate_threshold or any(r.status_code == 503 for r in readings):
            status = HealthStatus.CRITICAL
        elif error_rate >= self.error_rate_threshold or p95_latency > self.latency_threshold_ms:
            status = HealthStatus.DEGRADED
        else:
            status = HealthStatus.HEALTHY

        return ServiceHealthReport(
            service_name=service_name,
            status=status,
            p95_latency_ms=p95_latency,
            avg_latency_ms=avg_latency,
            error_rate=error_rate,
            total_requests=total_count,
            failed_requests=failed_count,
            anomalies=anomalies,
        )

    def clear_metrics(self, service_name: Optional[str] = None) -> None:
        """Clears readings for a given service or all services."""
        if service_name:
            self._readings.pop(service_name, None)
        else:
            self._readings.clear()
