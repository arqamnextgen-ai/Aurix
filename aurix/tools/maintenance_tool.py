"""Universal Tool Gateway adapter for AURIX Autonomous App Maintenance & Self-Healing Engine.

Provides zero-trust governed gateway access to continuous health monitoring,
live incident ingestion, automated reproduction test synthesis, canary rollbacks,
and autonomous Git Pull Request creation.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.maintenance.health_monitor import (
    LiveHealthMonitor,
    MetricReading,
    ServiceHealthReport,
)
from aurix.maintenance.bug_reproducer import (
    LiveBugReproducer,
    IncidentTrace,
    ReproductionTest,
    DefectSeverity,
)
from aurix.maintenance.self_healer import (
    AutonomousSelfHealer,
    HealingPlan,
    AutoPRSpec,
    RollbackRecord,
)


class AurixMaintenanceTool(BaseTool):
    """Tool adapter for autonomous app maintenance, bug reproduction, rollbacks, and self-healing."""

    name = "app_maintenance"
    description = (
        "Autonomous maintenance and self-healing engine: monitors live service health, "
        "reproduces defects on live sites with deterministic test synthesis, executes "
        "zero-downtime canary rollbacks, and generates verified Pull Requests with forensic diffs."
    )
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(
        self,
        health_monitor: Optional[LiveHealthMonitor] = None,
        bug_reproducer: Optional[LiveBugReproducer] = None,
        self_healer: Optional[AutonomousSelfHealer] = None,
    ) -> None:
        self.health_monitor = health_monitor or LiveHealthMonitor()
        self.bug_reproducer = bug_reproducer or LiveBugReproducer()
        self.self_healer = self_healer or AutonomousSelfHealer()

    def execute(
        self,
        action: Optional[str] = None,
        service_name: str = "aurix-app-service",
        endpoint: str = "/api/v1/resource",
        incident_id: Optional[str] = None,
        status_code: int = 500,
        latency_ms: float = 120.0,
        error_message: Optional[str] = None,
        stack_trace: Optional[str] = None,
        request_payload: Optional[Dict[str, Any]] = None,
        current_version: str = "v1.2.0",
        previous_stable_version: str = "v1.1.9",
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        if not action:
            return ToolResult(
                success=False,
                output=None,
                error=(
                    "Action parameter is required. Supported actions: 'record_metric', "
                    "'run_synthetic_canary', 'evaluate_health', 'reproduce_bug', "
                    "'synthesize_healing_plan', 'trigger_rollback', 'generate_auto_pr', "
                    "'execute_self_healing_cycle'."
                ),
            )

        try:
            if action == "record_metric":
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={
                            "dry_run": True,
                            "simulated_action": "record_metric",
                            "service_name": service_name,
                            "endpoint": endpoint,
                            "status_code": status_code,
                            "latency_ms": latency_ms,
                        },
                    )
                reading = self.health_monitor.record_metric(
                    service_name=service_name,
                    endpoint=endpoint,
                    status_code=status_code,
                    latency_ms=latency_ms,
                    error_message=error_message,
                )
                return ToolResult(success=True, output=reading.to_dict())

            elif action == "run_synthetic_canary":
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={
                            "dry_run": True,
                            "simulated_action": "run_synthetic_canary",
                            "service_name": service_name,
                            "endpoint": endpoint,
                        },
                    )
                canary = self.health_monitor.run_synthetic_canary_probe(
                    service_name=service_name,
                    endpoint=endpoint,
                    mock_response_status=status_code if status_code != 500 else 200,
                    mock_latency_ms=latency_ms,
                    mock_error=error_message,
                )
                return ToolResult(success=True, output=canary.to_dict())

            elif action == "evaluate_health":
                report = self.health_monitor.evaluate_health(service_name=service_name)
                return ToolResult(
                    success=True,
                    output=report.to_dict(),
                    metadata={"dry_run": dry_run},
                )

            elif action == "reproduce_bug":
                inc_id = incident_id or "inc-auto-001"
                incident = IncidentTrace(
                    incident_id=inc_id,
                    endpoint=endpoint,
                    http_method=kwargs.get("http_method", "POST"),
                    status_code=status_code,
                    request_payload=request_payload or {},
                    error_message=error_message or "Internal Server Error",
                    stack_trace=stack_trace or "",
                    severity=kwargs.get("severity", DefectSeverity.HIGH),
                )
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={
                            "dry_run": True,
                            "simulated_action": "reproduce_bug",
                            "incident_id": inc_id,
                            "endpoint": endpoint,
                        },
                    )
                repro_test = self.bug_reproducer.synthesize_reproduction_test(incident)
                executed_test = self.bug_reproducer.execute_reproduction(repro_test)
                root_cause = self.bug_reproducer.diagnose_root_cause(incident, executed_test)
                return ToolResult(
                    success=True,
                    output={
                        "reproduction_test": executed_test.to_dict(),
                        "root_cause": root_cause,
                    },
                )

            elif action == "trigger_rollback":
                reason = kwargs.get("reason", f"Automated rollback triggered for {service_name}")
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={
                            "dry_run": True,
                            "simulated_action": "trigger_rollback",
                            "service_name": service_name,
                            "rollback_from_version": current_version,
                            "rollback_to_version": previous_stable_version,
                            "reason": reason,
                        },
                    )
                rollback = self.self_healer.trigger_canary_rollback(
                    service_name=service_name,
                    current_version=current_version,
                    previous_stable_version=previous_stable_version,
                    reason=reason,
                )
                return ToolResult(success=True, output=rollback.to_dict())

            elif action == "execute_self_healing_cycle":
                # Orchestrates the end-to-end self-healing pipeline
                inc_id = incident_id or "inc-auto-cycle"
                incident = IncidentTrace(
                    incident_id=inc_id,
                    endpoint=endpoint,
                    http_method=kwargs.get("http_method", "POST"),
                    status_code=status_code,
                    request_payload=request_payload or {"count": 0},
                    error_message=error_message or "ZeroDivisionError: division by zero",
                    stack_trace=stack_trace or "File 'backend/main.py', line 45, in compute\n  result = total / count",
                    severity=DefectSeverity.HIGH,
                )
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={
                            "dry_run": True,
                            "simulated_action": "execute_self_healing_cycle",
                            "incident_id": inc_id,
                            "service_name": service_name,
                        },
                    )
                # 1. Synthesize repro test & execute
                repro_test = self.bug_reproducer.synthesize_reproduction_test(incident)
                repro_test = self.bug_reproducer.execute_reproduction(repro_test)
                root_cause = self.bug_reproducer.diagnose_root_cause(incident, repro_test)

                # 2. Plan healing & verify
                healing_plan = self.self_healer.synthesize_healing_plan(
                    incident=incident,
                    repro_test=repro_test,
                    root_cause=root_cause,
                    target_file=kwargs.get("target_file", "backend/main.py"),
                )
                verified = self.self_healer.verify_patch(healing_plan, repro_test)

                # 3. Rollback canary traffic
                rollback_record = self.self_healer.trigger_canary_rollback(
                    service_name=service_name,
                    current_version=current_version,
                    previous_stable_version=previous_stable_version,
                    reason=f"Canary failure: {incident.error_message}",
                )

                # 4. Generate Auto-PR
                auto_pr = self.self_healer.generate_auto_pr(
                    healing_plan=healing_plan,
                    repro_test=repro_test,
                )

                return ToolResult(
                    success=True,
                    output={
                        "incident": incident.to_dict(),
                        "reproduction_test": repro_test.to_dict(),
                        "root_cause": root_cause,
                        "healing_plan": healing_plan.to_dict(),
                        "verified_against_repro": verified,
                        "rollback_record": rollback_record.to_dict(),
                        "auto_pr": auto_pr.to_dict(),
                    },
                )

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unrecognized action '{action}'.",
                )

        except Exception as exc:
            return ToolResult(
                success=False,
                output=None,
                error=f"Error executing AurixMaintenanceTool action '{action}': {str(exc)}",
            )
