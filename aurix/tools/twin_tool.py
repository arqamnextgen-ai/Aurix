"""Universal Tool Gateway adapter for Digital Twin & State Modeling Subsystem.

Provides governed access to multi-dimensional state tracking across
repositories, cloud infrastructure, and team workloads with autonomous drift reconciliation.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.twin.repo_mirror import RepositoryStateMirror
from aurix.twin.cloud_shadow import CloudInfrastructureShadow, CloudProvider, ResourceType
from aurix.twin.team_shadow import TeamWorkShadow
from aurix.twin.sync_engine import ContinuousSyncEngine


class DigitalTwinTool(BaseTool):
    """Tool adapter for Digital Twin state inspection, telemetry updates, and drift reconciliation."""

    name = "digital_twin"
    description = (
        "Maintains a continuous synchronized Digital Twin across software repositories, multi-cloud "
        "infrastructure, and team workflows. Detects state drift and executes automated reconciliation."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(
        self,
        repo_mirror: Optional[RepositoryStateMirror] = None,
        cloud_shadow: Optional[CloudInfrastructureShadow] = None,
        team_shadow: Optional[TeamWorkShadow] = None,
        sync_engine: Optional[ContinuousSyncEngine] = None,
    ):
        self.repo_mirror = repo_mirror or RepositoryStateMirror()
        self.cloud_shadow = cloud_shadow or CloudInfrastructureShadow()
        self.team_shadow = team_shadow or TeamWorkShadow()
        self.sync_engine = sync_engine or ContinuousSyncEngine(
            repo_mirror=self.repo_mirror,
            cloud_shadow=self.cloud_shadow,
            team_shadow=self.team_shadow,
        )

    def execute(
        self,
        action: str,
        path: Optional[str] = None,
        content: Optional[str] = None,
        symbols: Optional[List[str]] = None,
        name: Optional[str] = None,
        provider: Optional[str] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        region: str = "us-east-1",
        cost_per_hour: float = 0.20,
        cpu_pct: float = 20.0,
        mem_pct: float = 30.0,
        member_id: Optional[str] = None,
        workload_delta: float = 0.0,
        ticket_id: Optional[str] = None,
        drift_id: Optional[str] = None,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes a Digital Twin operation."""
        action_upper = action.strip().upper()

        if action_upper == "GET_TWIN_SNAPSHOT":
            snapshot = self.sync_engine.get_composite_snapshot()
            return ToolResult(
                success=True,
                output=snapshot,
            )

        elif action_upper == "TRACK_REPO_FILE":
            if not path or content is None:
                return ToolResult(success=False, output=None, error="path and content parameters are required.")

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "TRACK_REPO_FILE", "path": path},
                    dry_run=True,
                )

            node = self.repo_mirror.track_file(path=path, content=content, symbols=symbols)
            return ToolResult(
                success=True,
                output={"tracked_file": node.to_dict()},
            )

        elif action_upper == "REGISTER_CLOUD_RESOURCE":
            res_name = name or "k8s-pod-worker"
            try:
                cp_enum = CloudProvider(provider.strip().upper()) if provider else CloudProvider.AWS
                rt_enum = ResourceType(resource_type.strip().upper()) if resource_type else ResourceType.COMPUTE_NODE
            except ValueError as e:
                return ToolResult(success=False, output=None, error=f"Invalid cloud parameter: {e}")

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "REGISTER_CLOUD_RESOURCE", "name": res_name},
                    dry_run=True,
                )

            res = self.cloud_shadow.register_resource(
                name=res_name,
                provider=cp_enum,
                resource_type=rt_enum,
                region=region,
                cost_per_hour=cost_per_hour,
            )
            return ToolResult(
                success=True,
                output={"resource": res.to_dict()},
            )

        elif action_upper == "UPDATE_CLOUD_TELEMETRY":
            if not resource_id:
                return ToolResult(success=False, output=None, error="resource_id is required.")

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "resource_id": resource_id, "cpu_pct": cpu_pct, "mem_pct": mem_pct},
                    dry_run=True,
                )

            ok = self.cloud_shadow.update_telemetry(resource_id=resource_id, cpu_pct=cpu_pct, mem_pct=mem_pct)
            return ToolResult(
                success=ok,
                output={"updated": ok, "resource_id": resource_id},
                error=None if ok else f"Resource '{resource_id}' not found.",
            )

        elif action_upper == "UPDATE_TEAM_WORKLOAD":
            if not member_id:
                return ToolResult(success=False, output=None, error="member_id is required.")

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "member_id": member_id, "delta": workload_delta},
                    dry_run=True,
                )

            ok = self.team_shadow.update_member_workload(
                member_id=member_id,
                delta=workload_delta,
                new_ticket_id=ticket_id,
            )
            return ToolResult(
                success=ok,
                output={"updated": ok, "member_id": member_id},
                error=None if ok else f"Member '{member_id}' not found.",
            )

        elif action_upper == "AUDIT_DRIFT":
            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "AUDIT_DRIFT"},
                    dry_run=True,
                )

            drifts = self.sync_engine.audit_drift()
            return ToolResult(
                success=True,
                output={
                    "drifts_detected_count": len(drifts),
                    "drifts": [d.to_dict() for d in drifts],
                },
            )

        elif action_upper == "RECONCILE_DRIFT":
            if not drift_id:
                return ToolResult(success=False, output=None, error="drift_id is required.")

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "RECONCILE_DRIFT", "drift_id": drift_id},
                    dry_run=True,
                )

            ok, msg = self.sync_engine.reconcile_drift(drift_id=drift_id)
            return ToolResult(
                success=ok,
                output={"reconciled": ok, "message": msg},
                error=None if ok else msg,
            )

        else:
            return ToolResult(
                success=False,
                output=None,
                error=(
                    f"Unknown action '{action}'. Supported actions: "
                    f"GET_TWIN_SNAPSHOT, TRACK_REPO_FILE, REGISTER_CLOUD_RESOURCE, "
                    f"UPDATE_CLOUD_TELEMETRY, UPDATE_TEAM_WORKLOAD, AUDIT_DRIFT, RECONCILE_DRIFT."
                ),
            )
