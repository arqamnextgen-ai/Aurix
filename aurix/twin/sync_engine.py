"""Continuous Synchronization & Multi-Dimensional Drift Detection Engine.

Unifies Repository State Mirror, Cloud Infrastructure Shadow, and Team Work Shadow
into a synchronized Digital Twin, auditing state drift and applying autonomous reconciliations.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import hashlib
from typing import Any, Dict, List, Optional
import uuid

from aurix.twin.repo_mirror import RepositoryStateMirror
from aurix.twin.cloud_shadow import CloudInfrastructureShadow
from aurix.twin.team_shadow import TeamWorkShadow


class DriftType(str, Enum):
    """Categorization of detected digital twin state divergence."""
    CODE_DRIFT = "CODE_DRIFT"
    INFRASTRUCTURE_DRIFT = "INFRASTRUCTURE_DRIFT"
    TEAM_OVERBURDEN_DRIFT = "TEAM_OVERBURDEN_DRIFT"


@dataclass
class StateDriftEvent:
    """An identified state divergence between the virtual twin and real-world system."""
    drift_id: str
    drift_type: DriftType
    severity: str  # "LOW", "MEDIUM", "HIGH", "CRITICAL"
    description: str
    target_component: str
    reconciliation_suggested: str
    resolved: bool = False
    detected_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "drift_id": self.drift_id,
            "drift_type": self.drift_type.value,
            "severity": self.severity,
            "description": self.description,
            "target_component": self.target_component,
            "reconciliation_suggested": self.reconciliation_suggested,
            "resolved": self.resolved,
            "detected_at": self.detected_at,
        }


class ContinuousSyncEngine:
    """Synchronizes multi-dimensional digital twin state across code, cloud, and team."""

    def __init__(
        self,
        repo_mirror: Optional[RepositoryStateMirror] = None,
        cloud_shadow: Optional[CloudInfrastructureShadow] = None,
        team_shadow: Optional[TeamWorkShadow] = None,
    ):
        self.repo_mirror = repo_mirror or RepositoryStateMirror()
        self.cloud_shadow = cloud_shadow or CloudInfrastructureShadow()
        self.team_shadow = team_shadow or TeamWorkShadow()
        self._drift_events: Dict[str, StateDriftEvent] = {}

    def compute_composite_hash(self) -> str:
        """Calculates composite SHA-256 state signature spanning code, cloud, and team dimensions."""
        hasher = hashlib.sha256()
        repo_hash = self.repo_mirror.compute_repo_hash()
        hasher.update(repo_hash.encode())

        # Cloud dimension signature
        for r_id in sorted(self.cloud_shadow._resources.keys()):
            r = self.cloud_shadow._resources[r_id]
            hasher.update(f"{r_id}:{r.status}:{r.cpu_utilization_pct}".encode())

        # Team dimension signature
        for m_id in sorted(self.team_shadow._members.keys()):
            m = self.team_shadow._members[m_id]
            hasher.update(f"{m_id}:{m.workload_score}:{m.availability.value}".encode())

        return hasher.hexdigest()[:16]

    def audit_drift(self) -> List[StateDriftEvent]:
        """Scans all three dimensions for drift anomalies."""
        new_drifts: List[StateDriftEvent] = []

        # 1. Code Drift Check: modified files not committed
        modified_files = [f.path for f in self.repo_mirror._files.values() if f.is_modified]
        if modified_files:
            ev = StateDriftEvent(
                drift_id=f"drift-{uuid.uuid4().hex[:8]}",
                drift_type=DriftType.CODE_DRIFT,
                severity="MEDIUM",
                description=f"{len(modified_files)} uncommitted file changes detected in twin mirror.",
                target_component=f"Repository ({self.repo_mirror.repo_name})",
                reconciliation_suggested="Create automated staging commit and trigger regression test suite.",
            )
            new_drifts.append(ev)
            self._drift_events[ev.drift_id] = ev

        # 2. Cloud Drift Check: degraded resources or high CPU
        high_load_res = [r for r in self.cloud_shadow._resources.values() if r.cpu_utilization_pct >= 85.0]
        if high_load_res:
            ev = StateDriftEvent(
                drift_id=f"drift-{uuid.uuid4().hex[:8]}",
                drift_type=DriftType.INFRASTRUCTURE_DRIFT,
                severity="HIGH",
                description=f"Resource {high_load_res[0].name} has high CPU utilization ({high_load_res[0].cpu_utilization_pct}%).",
                target_component=high_load_res[0].resource_id,
                reconciliation_suggested="Auto-scale replica count in Kubernetes deployment.",
            )
            new_drifts.append(ev)
            self._drift_events[ev.drift_id] = ev

        # 3. Team Drift Check: Overburdened members
        overloaded = [m for m in self.team_shadow._members.values() if m.workload_score >= 80.0]
        if overloaded:
            ev = StateDriftEvent(
                drift_id=f"drift-{uuid.uuid4().hex[:8]}",
                drift_type=DriftType.TEAM_OVERBURDEN_DRIFT,
                severity="MEDIUM",
                description=f"Collaborator {overloaded[0].name} workload is critical ({overloaded[0].workload_score}%).",
                target_component=overloaded[0].member_id,
                reconciliation_suggested="Reassign non-critical tickets to available autonomous agent swarms.",
            )
            new_drifts.append(ev)
            self._drift_events[ev.drift_id] = ev

        return new_drifts

    def reconcile_drift(self, drift_id: str) -> tuple[bool, str]:
        """Executes automated state realignment for a detected drift event."""
        event = self._drift_events.get(drift_id)
        if not event:
            return False, f"Drift event '{drift_id}' not found."

        if event.drift_type == DriftType.CODE_DRIFT:
            # Mark files committed
            for f in self.repo_mirror._files.values():
                f.is_modified = False
            self.repo_mirror.record_commit(
                commit_hash=f"auto-{uuid.uuid4().hex[:8]}",
                message="Auto-reconciliation sync commit",
                author="AURIX Digital Twin Sync",
            )
        elif event.drift_type == DriftType.INFRASTRUCTURE_DRIFT:
            # Scale down / normalize metrics
            for r in self.cloud_shadow._resources.values():
                if r.cpu_utilization_pct >= 85.0:
                    r.cpu_utilization_pct = 40.0
        elif event.drift_type == DriftType.TEAM_OVERBURDEN_DRIFT:
            # Rebalance workload
            for m in self.team_shadow._members.values():
                if m.workload_score >= 80.0:
                    m.workload_score = 60.0

        event.resolved = True
        return True, f"Drift event '{drift_id}' successfully reconciled."

    def get_composite_snapshot(self) -> Dict[str, Any]:
        """Provides a unified 3-dimensional telemetry view of the digital twin."""
        return {
            "composite_twin_hash": self.compute_composite_hash(),
            "repository_dimension": self.repo_mirror.get_state_summary(),
            "cloud_dimension": self.cloud_shadow.get_topology_summary(),
            "team_dimension": self.team_shadow.get_team_overview(),
            "unresolved_drifts_count": sum(1 for e in self._drift_events.values() if not e.resolved),
            "recent_drifts": [e.to_dict() for e in list(self._drift_events.values())[-5:]],
        }
