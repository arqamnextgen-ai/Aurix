"""Unit tests for AURIX Autonomous App Maintenance & Self-Healing Engine (Milestone 36).

Verifies live health monitoring, synthetic canary probes, anomaly classification,
live bug reproduction harness synthesis with AST checks, root cause diagnosis,
hotfix patch synthesis, canary rollbacks, Auto-PR creation, and Universal Tool Gateway safety.
"""

import ast
import pytest

from aurix.maintenance.health_monitor import (
    LiveHealthMonitor,
    HealthStatus,
    AnomalyType,
)
from aurix.maintenance.bug_reproducer import (
    LiveBugReproducer,
    IncidentTrace,
    DefectSeverity,
    ReproductionStatus,
)
from aurix.maintenance.self_healer import (
    AutonomousSelfHealer,
    HealingActionType,
)
from aurix.tools.maintenance_tool import AurixMaintenanceTool
from aurix.security.risk_tiers import RiskTier


def test_health_monitor_metrics_and_anomalies():
    """Verifies telemetry ingestion, statistical thresholds, canary probes, and anomaly detection."""
    monitor = LiveHealthMonitor(latency_threshold_ms=200.0, error_rate_threshold=0.10)
    service = "billing-api"

    # Ingest 10 healthy readings
    for i in range(10):
        monitor.record_metric(service, "/api/v1/charge", status_code=200, latency_ms=50.0 + i * 5)

    # Ingest synthetic canary probe
    canary = monitor.run_synthetic_canary_probe(service, "/healthz", mock_response_status=200, mock_latency_ms=30.0)
    assert canary.is_canary_probe is True
    assert canary.status_code == 200

    report = monitor.evaluate_health(service)
    assert report.status == HealthStatus.HEALTHY
    assert report.error_rate == 0.0
    assert len(report.anomalies) == 0

    # Inject high latency readings and 500 errors to trigger DEGRADED/CRITICAL
    for _ in range(5):
        monitor.record_metric(service, "/api/v1/charge", status_code=500, latency_ms=450.0, error_message="Database lock timeout")

    degraded_report = monitor.evaluate_health(service)
    assert degraded_report.status in [HealthStatus.DEGRADED, HealthStatus.CRITICAL]
    assert degraded_report.failed_requests == 5
    assert degraded_report.p95_latency_ms > 200.0
    anomaly_types = [a["type"] for a in degraded_report.anomalies]
    assert AnomalyType.LATENCY_SPIKE.value in anomaly_types or AnomalyType.STATUS_5XX.value in anomaly_types


def test_live_bug_reproduction_test_synthesis():
    """Verifies that the bug reproducer synthesizes valid AST Python tests and reproduces defects."""
    reproducer = LiveBugReproducer()
    incident = IncidentTrace(
        incident_id="inc-7749",
        endpoint="/api/v1/metrics/calculate",
        http_method="POST",
        status_code=500,
        request_payload={"total": 100, "count": 0},
        error_message="ZeroDivisionError: division by zero",
        stack_trace="File 'backend/calc.py', line 12, in compute\n  return total / count\nZeroDivisionError",
        severity=DefectSeverity.HIGH,
    )

    repro_test = reproducer.synthesize_reproduction_test(incident)
    assert repro_test.incident_id == "inc-7749"
    assert "test_reproduce_incident_inc_7749" in repro_test.test_name

    # Check that test_code passes Python AST syntax check
    parsed_ast = ast.parse(repro_test.test_code)
    assert isinstance(parsed_ast, ast.Module)

    # Execute simulated reproduction
    executed = reproducer.execute_reproduction(repro_test)
    assert executed.status == ReproductionStatus.REPRODUCED_CONFIRMED

    # Diagnose root cause
    diagnosis = reproducer.diagnose_root_cause(incident, executed)
    assert diagnosis["category"] == "ZERO_DIVISION_ERROR"
    assert diagnosis["reproduction_confirmed"] is True
    assert "division" in diagnosis["suggested_fix"].lower()


def test_self_healer_patch_synthesis_and_verification():
    """Verifies that autonomous self-healer formulates targeted patches and verifies them against repro."""
    healer = AutonomousSelfHealer()
    reproducer = LiveBugReproducer()

    incident = IncidentTrace(
        incident_id="inc-8821",
        endpoint="/api/v1/users/lookup",
        http_method="POST",
        status_code=500,
        request_payload={"user_id": 42},
        error_message="KeyError: 'required_key'",
        stack_trace="KeyError: 'required_key'",
        severity=DefectSeverity.MEDIUM,
    )
    repro = reproducer.synthesize_reproduction_test(incident)
    repro = reproducer.execute_reproduction(repro)
    root_cause = reproducer.diagnose_root_cause(incident, repro)

    healing_plan = healer.synthesize_healing_plan(
        incident=incident,
        repro_test=repro,
        root_cause=root_cause,
        target_file="backend/handlers.py",
    )
    assert healing_plan.action_type == HealingActionType.PATCH_HOTFIX
    assert "diff_patch" in healing_plan.to_dict()
    assert ".get(" in healing_plan.diff_patch

    # Verification pass
    verified = healer.verify_patch(healing_plan, repro)
    assert verified is True
    assert healing_plan.verified_against_repro is True


def test_canary_rollback_and_auto_pr_generation():
    """Verifies zero-downtime canary rollback records and full Auto-PR generation specs."""
    healer = AutonomousSelfHealer()
    reproducer = LiveBugReproducer()

    incident = IncidentTrace(
        incident_id="inc-9932",
        endpoint="/api/v1/checkout",
        status_code=500,
        error_message="Connection timeout to payment gateway",
    )
    repro = reproducer.synthesize_reproduction_test(incident)
    repro = reproducer.execute_reproduction(repro)
    root_cause = {"category": "UPSTREAM_TIMEOUT_OR_IO"}

    healing_plan = healer.synthesize_healing_plan(incident, repro, root_cause)
    healer.verify_patch(healing_plan, repro)

    # Rollback execution
    rollback = healer.trigger_canary_rollback(
        service_name="checkout-service",
        current_version="v2.1.0-canary",
        previous_stable_version="v2.0.4",
        reason="Upstream payment timeout spike",
    )
    assert rollback.service_name == "checkout-service"
    assert rollback.rollback_to_version == "v2.0.4"
    assert rollback.traffic_shift_pct == 100.0

    # Auto-PR generation
    pr_spec = healer.generate_auto_pr(healing_plan, repro)
    assert pr_spec.branch_name == "aurix/self-heal-inc-9932"
    assert "AURIX Self-Healing Autonomous Pull Request" in pr_spec.description
    assert pr_spec.safety_review["zero_trust_validated"] is True
    assert pr_spec.status == "OPEN"


def test_universal_tool_gateway_maintenance_adapter():
    """Verifies AurixMaintenanceTool Gateway integration, dry-run safety, and full cycle execution."""
    tool = AurixMaintenanceTool()
    assert tool.name == "app_maintenance"
    assert tool.risk_tier == RiskTier.HIGH
    assert tool.supports_dry_run is True

    # 1. Test dry-run safety
    dry_run_res = tool.execute(
        action="trigger_rollback",
        service_name="auth-service",
        current_version="v3.0.0",
        previous_stable_version="v2.9.0",
        dry_run=True,
    )
    assert dry_run_res.success is True
    assert dry_run_res.output["dry_run"] is True
    assert dry_run_res.output["rollback_to_version"] == "v2.9.0"

    # 2. Test live metrics recording and evaluation
    record_res = tool.execute(
        action="record_metric",
        service_name="order-api",
        endpoint="/orders",
        status_code=200,
        latency_ms=45.0,
    )
    assert record_res.success is True
    assert record_res.output["status_code"] == 200

    eval_res = tool.execute(
        action="evaluate_health",
        service_name="order-api",
    )
    assert eval_res.success is True
    assert eval_res.output["service_name"] == "order-api"

    # 3. Test full autonomous self-healing cycle
    cycle_res = tool.execute(
        action="execute_self_healing_cycle",
        service_name="calc-api",
        endpoint="/api/v1/divide",
        incident_id="inc-calc-001",
        status_code=500,
        request_payload={"count": 0},
        error_message="ZeroDivisionError: integer division or modulo by zero",
        current_version="v1.4.1",
        previous_stable_version="v1.4.0",
    )
    assert cycle_res.success is True
    out = cycle_res.output
    assert out["reproduction_test"]["status"] == ReproductionStatus.REPRODUCED_CONFIRMED.value
    assert out["root_cause"]["category"] == "ZERO_DIVISION_ERROR"
    assert out["verified_against_repro"] is True
    assert out["rollback_record"]["rollback_to_version"] == "v1.4.0"
    assert out["auto_pr"]["branch_name"] == "aurix/self-heal-inc-calc-001"
