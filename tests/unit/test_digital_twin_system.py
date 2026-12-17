"""Unit tests for Milestone 21: Digital Twin & State Modeling Subsystem."""

import pytest
from aurix.twin.repo_mirror import (
    RepoFileNode,
    GitBranchState,
    RepositoryStateMirror,
)
from aurix.twin.cloud_shadow import (
    CloudProvider,
    ResourceType,
    CloudResource,
    CloudInfrastructureShadow,
)
from aurix.twin.team_shadow import (
    MemberAvailability,
    TeamMemberShadow,
    TeamWorkShadow,
)
from aurix.twin.sync_engine import (
    DriftType,
    StateDriftEvent,
    ContinuousSyncEngine,
)
from aurix.tools.twin_tool import DigitalTwinTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def test_repository_state_mirror():
    repo = RepositoryStateMirror(repo_name="aurix-kernel")
    summary = repo.get_state_summary()
    assert summary["repo_name"] == "aurix-kernel"
    assert summary["tracked_files_count"] >= 3
    assert len(summary["composite_state_hash"]) == 16

    # Track a new file
    node = repo.track_file("src/twin/engine.py", "def run(): pass\n", symbols=["run"])
    assert node.path == "src/twin/engine.py"
    assert node.is_modified is True

    # Record commit
    repo.record_commit("commit-abc123", "Initial twin commit", "Architect")
    assert repo.get_state_summary()["commits_recorded"] == 1
    assert repo._branches["main"].head_commit == "commit-abc123"


def test_cloud_infrastructure_shadow():
    cloud = CloudInfrastructureShadow(shadow_id="prod-mesh-shadow")
    summary = cloud.get_topology_summary()
    assert summary["total_resources"] >= 3
    assert summary["estimated_burn_rate_usd_hr"] > 0.0

    # Register new resource
    res = cloud.register_resource(
        name="edge-relay-node-05",
        provider=CloudProvider.AWS,
        resource_type=ResourceType.COMPUTE_NODE,
        region="eu-west-1",
        cost_per_hour=0.35,
    )
    assert res.provider == CloudProvider.AWS
    assert res.cost_per_hour_usd == 0.35

    # Update telemetry
    ok = cloud.update_telemetry(res.resource_id, cpu_pct=78.0, mem_pct=64.0)
    assert ok is True
    assert cloud._resources[res.resource_id].cpu_utilization_pct == 78.0


def test_team_work_shadow():
    team = TeamWorkShadow(team_name="core-dev-engineers")
    overview = team.get_team_overview()
    assert overview["total_members"] >= 3
    assert overview["average_workload_pct"] > 0.0

    # Update member workload to critical threshold
    ok = team.update_member_workload("dev-01", delta=20.0, new_ticket_id="HOTFIX-999")
    assert ok is True
    assert "HOTFIX-999" in team._members["dev-01"].active_ticket_ids

    # Check overburdened detection
    updated_overview = team.get_team_overview()
    assert any("Alice" in name for name in updated_overview["overburdened_members"])


def test_continuous_sync_engine_drift_and_reconciliation():
    repo = RepositoryStateMirror()
    cloud = CloudInfrastructureShadow()
    team = TeamWorkShadow()
    sync = ContinuousSyncEngine(repo_mirror=repo, cloud_shadow=cloud, team_shadow=team)

    initial_hash = sync.compute_composite_hash()
    assert len(initial_hash) == 16

    # 1. Inject code drift (modified uncommitted file)
    repo.track_file("src/uncommitted.py", "x = 1\n")

    # 2. Inject cloud drift (high CPU resource)
    cloud.register_resource("spiking-pod", CloudProvider.KUBERNETES, ResourceType.K8S_POD)
    pod_id = next(r_id for r_id, r in cloud._resources.items() if r.name == "spiking-pod")
    cloud.update_telemetry(pod_id, cpu_pct=92.0, mem_pct=88.0)

    # 3. Inject team drift (overload member)
    team.update_member_workload("dev-02", delta=40.0)

    # Audit drifts
    drifts = sync.audit_drift()
    assert len(drifts) >= 3
    drift_types = {d.drift_type for d in drifts}
    assert DriftType.CODE_DRIFT in drift_types
    assert DriftType.INFRASTRUCTURE_DRIFT in drift_types
    assert DriftType.TEAM_OVERBURDEN_DRIFT in drift_types

    # Reconcile code drift
    code_drift = next(d for d in drifts if d.drift_type == DriftType.CODE_DRIFT)
    ok, msg = sync.reconcile_drift(code_drift.drift_id)
    assert ok is True
    assert code_drift.resolved is True

    # Check composite snapshot
    snapshot = sync.get_composite_snapshot()
    assert snapshot["unresolved_drifts_count"] == len(drifts) - 1


def test_digital_twin_tool_and_gateway():
    tool = DigitalTwinTool()
    gateway = UniversalToolGateway()
    gateway.register_tool(tool)

    # 1. Snapshot query
    res_snap = tool.execute(action="GET_TWIN_SNAPSHOT")
    assert res_snap.success is True
    assert "composite_twin_hash" in res_snap.output

    # 2. Dry run
    res_dry = tool.execute(action="TRACK_REPO_FILE", path="test.py", content="pass", dry_run=True)
    assert res_dry.success is True
    assert res_dry.dry_run is True

    # 3. Track repo file
    res_track = tool.execute(action="TRACK_REPO_FILE", path="aurix/twin/test_module.py", content="x = 42\n")
    assert res_track.success is True
    assert res_track.output["tracked_file"]["path"] == "aurix/twin/test_module.py"

    # 4. Audit drift
    res_audit = tool.execute(action="AUDIT_DRIFT")
    assert res_audit.success is True
    assert res_audit.output["drifts_detected_count"] >= 1
    drift_id = res_audit.output["drifts"][0]["drift_id"]

    # 5. Reconcile drift via gateway request
    req = ToolRequest(
        tool_name="digital_twin",
        arguments={"action": "RECONCILE_DRIFT", "drift_id": drift_id},
    )
    gw_res = gateway.execute_request(req)
    assert gw_res.success is True
    assert gw_res.output["reconciled"] is True
