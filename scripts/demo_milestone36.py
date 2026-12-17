"""End-to-end demonstration script for Milestone 36: Autonomous App Maintenance & Self-Healing.

Demonstrates the 5 core stages of the M36 engine:
1. Live Service & API Telemetry Ingestion with Synthetic Canary Probes
2. Production Incident Ingestion & Deterministic Bug Reproduction Synthesis (AST verified)
3. Automated Diagnostic Root Cause Analysis & Targeted Hotfix Patch Synthesis
4. Verification Pass & Zero-Downtime Canary Rollback
5. Autonomous Git Pull Request Spec Generation & Universal Tool Gateway Invocation
"""

import json
import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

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


def print_banner(text: str) -> None:
    border = "=" * 80
    print(f"\n{border}")
    print(f" {text}")
    print(f"{border}\n")


def print_section(stage: int, title: str) -> None:
    print(f"\n{'#' * 70}")
    print(f" [STAGE {stage}] {title}")
    print(f"{'#' * 70}\n")


def run_demo() -> None:
    print_banner("AURIX MILESTONE 36: AUTONOMOUS APP MAINTENANCE & SELF-HEALING")
    start_total = time.perf_counter()

    # -------------------------------------------------------------------------
    # STAGE 1: Live Telemetry & Synthetic Canary Probing
    # -------------------------------------------------------------------------
    print_section(1, "Live Telemetry Ingestion & Synthetic Canary Probes")
    monitor = LiveHealthMonitor(latency_threshold_ms=180.0, error_rate_threshold=0.08)
    service = "aurix-production-api"

    print("[*] Recording baseline production request telemetry...")
    for idx in range(15):
        monitor.record_metric(
            service_name=service,
            endpoint="/api/v1/projects",
            status_code=200,
            latency_ms=40.0 + (idx * 3.5),
        )

    print("[*] Executing synthetic canary health probes...")
    canary = monitor.run_synthetic_canary_probe(
        service_name=service,
        endpoint="/healthz",
        mock_response_status=200,
        mock_latency_ms=28.5,
    )
    print(f"    Canary Status Code : {canary.status_code}")
    print(f"    Canary Latency     : {canary.latency_ms} ms")
    print(f"    Is Canary Probe    : {canary.is_canary_probe}")

    print("\n[*] Simulating production degradation: injecting HTTP 500 errors and latency spikes...")
    for _ in range(6):
        monitor.record_metric(
            service_name=service,
            endpoint="/api/v1/compute/stats",
            status_code=500,
            latency_ms=420.0,
            error_message="ZeroDivisionError: integer division or modulo by zero",
        )

    report = monitor.evaluate_health(service)
    print(f"    Service Status     : [{report.status.value}]")
    print(f"    Total Telemetry    : {report.total_requests} requests")
    print(f"    Failed Requests    : {report.failed_requests}")
    print(f"    Error Rate         : {report.error_rate * 100:.2f}%")
    print(f"    P95 Latency        : {report.p95_latency_ms:.2f} ms")
    print(f"    Detected Anomalies : {len(report.anomalies)}")
    for anom in report.anomalies:
        print(f"      - Type: {anom.get('type')}, Details: {anom.get('message', anom.get('error_message'))}")

    # -------------------------------------------------------------------------
    # STAGE 2: Automated Live Bug Reproduction & Test Synthesis
    # -------------------------------------------------------------------------
    print_section(2, "Production Incident Capture & Deterministic Repro Synthesis")
    reproducer = LiveBugReproducer()

    incident = IncidentTrace(
        incident_id="INC-2026-9810",
        endpoint="/api/v1/compute/stats",
        http_method="POST",
        status_code=500,
        request_payload={"dataset_id": 992, "count": 0, "total": 450},
        query_params={"format": "json"},
        error_message="ZeroDivisionError: division by zero",
        stack_trace="""Traceback (most recent call last):
  File "backend/routers/stats.py", line 42, in calculate_average
    average = total / count
ZeroDivisionError: division by zero""",
        severity=DefectSeverity.HIGH,
    )

    print(f"[*] Ingested Live Incident Trace: {incident.incident_id}")
    print(f"    Endpoint       : {incident.endpoint} ({incident.http_method})")
    print(f"    Status Code    : {incident.status_code}")
    print(f"    Payload        : {incident.request_payload}")
    print(f"    Error Signature: {incident.error_message}")

    print("\n[*] Synthesizing deterministic reproduction test module (validating AST syntax)...")
    repro_test = reproducer.synthesize_reproduction_test(incident)
    print(f"    Synthesized Test ID  : {repro_test.test_id}")
    print(f"    Test Function Name   : {repro_test.test_name}")
    print("    Test Snippet:")
    for line in repro_test.test_code.splitlines()[:16]:
        print(f"      {line}")
    print("      ...")

    print("\n[*] Executing automated reproduction harness...")
    executed_test = reproducer.execute_reproduction(repro_test)
    print(f"    Reproduction Status : [{executed_test.status.value}]")
    print(f"    Repro Evidence      : {executed_test.reproduction_output.strip()[:100]}...")

    # -------------------------------------------------------------------------
    # STAGE 3: Root Cause Diagnosis & Hotfix Patch Synthesis
    # -------------------------------------------------------------------------
    print_section(3, "Root Cause Diagnosis & Targeted Patch Synthesis")
    root_cause = reproducer.diagnose_root_cause(incident, executed_test)
    print(f"    Root Cause Category : {root_cause['category']}")
    print(f"    Remediation Vector  : {root_cause['suggested_fix']}")

    healer = AutonomousSelfHealer()
    print("\n[*] Synthesizing autonomous hotfix remediation plan...")
    healing_plan = healer.synthesize_healing_plan(
        incident=incident,
        repro_test=executed_test,
        root_cause=root_cause,
        target_file="backend/routers/stats.py",
    )
    print(f"    Remediation Plan ID : {healing_plan.plan_id}")
    print(f"    Action Type         : {healing_plan.action_type.value}")
    print(f"    Target File         : {healing_plan.target_file}")
    print(f"    Description         : {healing_plan.description}")
    print("\n    Unified Diff Patch:")
    for line in healing_plan.diff_patch.splitlines():
        print(f"      {line}")

    # -------------------------------------------------------------------------
    # STAGE 4: Patch Verification & Zero-Downtime Canary Rollback
    # -------------------------------------------------------------------------
    print_section(4, "Patch Verification & Zero-Downtime Rollback")
    print("[*] Evaluating hotfix patch against deterministic reproduction test...")
    verified = healer.verify_patch(healing_plan, executed_test)
    print(f"    Verification Result : {'PASSED (Defect Resolved)' if verified else 'FAILED'}")
    print(f"    Verified Against Repro: {healing_plan.verified_against_repro}")

    print("\n[*] Triggering immediate zero-downtime canary rollback to safeguard production ingress...")
    rollback = healer.trigger_canary_rollback(
        service_name=service,
        current_version="v2.4.0-canary",
        previous_stable_version="v2.3.9",
        reason="ZeroDivisionError spike on /api/v1/compute/stats (INC-2026-9810)",
    )
    print(f"    Rollback Execution ID : {rollback.record_id}")
    print(f"    Rollback Target       : {rollback.rollback_to_version} (from {rollback.rollback_from_version})")
    print(f"    Traffic Shift         : {rollback.traffic_shift_pct}% routed to stable release")
    print(f"    Rollback Status       : [{rollback.status}]")

    # -------------------------------------------------------------------------
    # STAGE 5: Autonomous PR Generation & Universal Tool Gateway
    # -------------------------------------------------------------------------
    print_section(5, "Autonomous Git PR Generation & Tool Gateway Invocation")
    auto_pr = healer.generate_auto_pr(healing_plan, executed_test)
    print(f"    Auto-PR ID     : {auto_pr.pr_id}")
    print(f"    Target Branch  : {auto_pr.branch_name}")
    print(f"    PR Title       : {auto_pr.title}")
    print(f"    Safety Review  : {json.dumps(auto_pr.safety_review, indent=6)}")

    print("\n[*] Invoking AurixMaintenanceTool via Universal Tool Gateway...")
    tool = AurixMaintenanceTool()
    tool_result = tool.execute(
        action="execute_self_healing_cycle",
        service_name=service,
        endpoint=incident.endpoint,
        incident_id=incident.incident_id,
        status_code=500,
        request_payload=incident.request_payload,
        error_message=incident.error_message,
        current_version="v2.4.0-canary",
        previous_stable_version="v2.3.9",
    )
    print(f"    Gateway Tool Execution: {'SUCCESS' if tool_result.success else 'FAILED'}")
    print(f"    Tool Risk Tier        : {tool.risk_tier.value}")
    print(f"    Dry Run Capability    : {tool.supports_dry_run}")
    print(f"    Gateway Output PR ID  : {tool_result.output['auto_pr']['pr_id']}")
    print(f"    Gateway Output Branch : {tool_result.output['auto_pr']['branch_name']}")

    elapsed = (time.perf_counter() - start_total) * 1000
    print_banner(f"MILESTONE 36 COMPLETED SUCCESSFULLY IN {elapsed:.2f} ms")


if __name__ == "__main__":
    run_demo()
