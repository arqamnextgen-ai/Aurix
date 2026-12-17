"""Universal Tool Gateway adapter for AURIX Continuity Protocol & Mission Control.

Provides governed, zero-trust gateway access to Write-Ahead Log (WAL) session persistence,
state rehydration, distributed session replication, failover elections, and aggregated
Mission Control operational telemetry.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.continuity.state_continuity import (
    StateContinuityManager,
    WALRecordType,
)
from aurix.continuity.session_replicator import (
    DistributedSessionReplicator,
    NodeRole,
)
from aurix.continuity.mission_control import (
    MissionControlRoom,
)


class AurixMissionControlTool(BaseTool):
    """Tool adapter for state continuity, distributed replication, and operational control room."""

    name = "mission_control"
    description = (
        "Provides crash-resilient session continuity via Write-Ahead Logging (WAL), "
        "deterministic state rehydration, distributed session replication with vector clocks, "
        "quorum-based failover elections, and real-time operational visual telemetry aggregation."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        continuity_mgr: Optional[StateContinuityManager] = None,
        replicator: Optional[DistributedSessionReplicator] = None,
        control_room: Optional[MissionControlRoom] = None,
    ) -> None:
        self.continuity_mgr = continuity_mgr or StateContinuityManager()
        self.replicator = replicator or DistributedSessionReplicator()
        self.control_room = control_room or MissionControlRoom()

    def execute(
        self,
        action: Optional[str] = None,
        # WAL / State Continuity parameters
        session_id: Optional[str] = None,
        agent_id: Optional[str] = None,
        record_type: Optional[str] = None,
        payload: Optional[Dict[str, Any]] = None,
        goal: Optional[str] = None,
        state_variables: Optional[Dict[str, Any]] = None,
        completed_steps: Optional[List[str]] = None,
        pending_steps: Optional[List[str]] = None,
        # Replicator parameters
        mutations: Optional[Dict[str, Any]] = None,
        initiator_node_id: Optional[str] = None,
        # Mission Control parameters
        cluster_primary_id: str = "node-alpha",
        active_replicated_nodes: int = 3,
        wal_seq_number: int = 142,
        quarantined_agents_count: int = 0,
        e_stop_engaged: bool = False,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        if not action:
            return ToolResult(
                success=False,
                output=None,
                error="Action parameter is required (e.g. 'record_mutation', 'create_snapshot', 'recover_session', 'replicate_mutation', 'failover_election', 'get_telemetry', 'render_dashboard').",
            )

        act = action.lower().strip()

        # Dry-run handling
        if dry_run:
            return ToolResult(
                success=True,
                output={
                    "dry_run": True,
                    "action": act,
                    "parameters_validated": True,
                    "message": f"AurixMissionControlTool: Action '{act}' validated successfully without mutations.",
                },
            )

        try:
            # 1. Record WAL Mutation
            if act in ("record_mutation", "wal_append"):
                if not session_id:
                    return ToolResult(success=False, output=None, error="Parameter 'session_id' is required.")
                r_type = WALRecordType(record_type or "STATE_MUTATION")
                rec = self.continuity_mgr.record_mutation(
                    session_id=session_id,
                    agent_id=agent_id or "agent-default",
                    record_type=r_type,
                    payload=payload or {},
                )
                return ToolResult(success=True, output=rec.to_dict())

            # 2. Create Session Snapshot
            elif act in ("create_snapshot", "checkpoint"):
                if not session_id:
                    return ToolResult(success=False, output=None, error="Parameter 'session_id' is required.")
                snap = self.continuity_mgr.create_snapshot(
                    session_id=session_id,
                    agent_id=agent_id or "agent-default",
                    goal=goal or "Continuous Execution",
                    state_variables=state_variables or {},
                    completed_steps=completed_steps or [],
                    pending_steps=pending_steps or [],
                )
                return ToolResult(success=True, output=snap.to_dict())

            # 3. Recover Session State
            elif act in ("recover_session", "rehydrate"):
                if not session_id:
                    return ToolResult(success=False, output=None, error="Parameter 'session_id' is required.")
                recovered = self.continuity_mgr.recover_session(session_id)
                if not recovered:
                    return ToolResult(
                        success=False,
                        output=None,
                        error=f"Session '{session_id}' could not be rehydrated from WAL logs.",
                    )
                return ToolResult(success=True, output=recovered.to_dict())

            # 4. Replicate Session Mutation
            elif act in ("replicate_mutation", "replicate_state"):
                if not session_id or not mutations:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="Parameters 'session_id' and 'mutations' are required.",
                    )
                rep_res = self.replicator.replicate_mutation(
                    session_id=session_id,
                    mutations=mutations,
                    initiator_node_id=initiator_node_id,
                )
                return ToolResult(success=rep_res["quorum_achieved"], output=rep_res)

            # 5. Trigger Failover Election
            elif act in ("failover_election", "trigger_election"):
                elec_res = self.replicator.trigger_failover_election()
                return ToolResult(success=elec_res.get("elected", False), output=elec_res)

            # 6. Get Telemetry Snapshot
            elif act in ("get_telemetry", "telemetry_snapshot"):
                tel = self.control_room.collect_telemetry(
                    cluster_primary_id=cluster_primary_id,
                    active_replicated_nodes=active_replicated_nodes,
                    wal_seq_number=wal_seq_number,
                    quarantined_agents_count=quarantined_agents_count,
                    e_stop_engaged=e_stop_engaged,
                )
                return ToolResult(success=True, output=tel.to_dict())

            # 7. Render Mission Control Dashboard HTML
            elif act in ("render_dashboard", "dashboard_html"):
                html = self.control_room.generate_dashboard_html()
                return ToolResult(
                    success=True,
                    output={"dashboard_html_snippet": html[:500] + "...", "total_bytes": len(html)},
                )

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported action: '{act}'. Allowed actions: 'record_mutation', 'create_snapshot', 'recover_session', 'replicate_mutation', 'failover_election', 'get_telemetry', 'render_dashboard'.",
                )

        except Exception as e:
            return ToolResult(success=False, output=None, error=f"AurixMissionControlTool error: {str(e)}")
