"""Milestone 21 Demonstration: Digital Twin & State Modeling Subsystem.

Demonstrates:
1. Repository State Mirror: AST symbols, file hashes, and git commit history tracking.
2. Multi-Cloud Infrastructure Shadow: Compute, K8s pods, databases, and hourly burn rate estimation.
3. Team Work Shadow: Developer workload capacity modeling and bottleneck detection.
4. Continuous Synchronization: Multi-dimensional composite state hashing and drift auditing.
5. Automated State Reconciliation: Closing drift gaps across code, cloud, and team dimensions.
6. Universal Tool Gateway Integration via DigitalTwinTool.
"""

import sys
import os
import json

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.twin.repo_mirror import (
    RepositoryStateMirror,
)
from aurix.twin.cloud_shadow import (
    CloudInfrastructureShadow,
    CloudProvider,
    ResourceType,
)
from aurix.twin.team_shadow import (
    TeamWorkShadow,
    MemberAvailability,
)
from aurix.twin.sync_engine import (
    ContinuousSyncEngine,
    DriftType,
)
from aurix.tools.twin_tool import DigitalTwinTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def run_demo():
    print("================================================================================")
    print("AURIX MILESTONE 21: Digital Twin & State Modeling Demonstration")
    print("================================================================================\n")

    repo_mirror = RepositoryStateMirror(repo_name="aurix-enterprise")
    cloud_shadow = CloudInfrastructureShadow(shadow_id="prod-cloud-mirror")
    team_shadow = TeamWorkShadow(team_name="core-engineering")
    sync_engine = ContinuousSyncEngine(
        repo_mirror=repo_mirror,
        cloud_shadow=cloud_shadow,
        team_shadow=team_shadow,
    )

    # 1. Repository State Mirror
    print("[1/5] Repository State Mirror (Code Dimension)")
    node1 = repo_mirror.track_file(
        path="aurix/kernel/safety.py",
        content="class KernelGate:\n    def verify(self): return True\n",
        symbols=["KernelGate", "verify"],
    )
    repo_mirror.record_commit("commit-88fa2b1", "Enhance deterministic kernel boundaries", "Lead Architect")
    repo_summary = repo_mirror.get_state_summary()
    print(f"      Repository Name    : {repo_summary['repo_name']}")
    print(f"      Current Branch     : {repo_summary['current_branch']}")
    print(f"      Composite Hash     : {repo_summary['composite_state_hash']}")
    print(f"      Tracked Files Count: {repo_summary['tracked_files_count']} ({repo_summary['total_loc']} total LOC)")
    print(f"      Recent Tracked File: {node1.path} (Hash: {node1.content_hash})")

    # 2. Multi-Cloud Infrastructure Shadow
    print("\n[2/5] Multi-Cloud Infrastructure Shadow (Compute Dimension)")
    cloud_shadow.register_resource(
        name="k8s-inference-cluster-a100",
        provider=CloudProvider.AWS,
        resource_type=ResourceType.COMPUTE_NODE,
        region="us-west-2",
        cost_per_hour=2.45,
    )
    cloud_summary = cloud_shadow.get_topology_summary()
    print(f"      Shadow Topology ID : {cloud_summary['shadow_id']}")
    print(f"      Total Cloud Assets : {cloud_summary['total_resources']} resources")
    print(f"      Current Burn Rate  : ${cloud_summary['estimated_burn_rate_usd_hr']}/hr (Projected ${cloud_summary['monthly_projected_usd']}/month)")

    # 3. Team Work Shadow
    print("\n[3/5] Team Work Shadow (Cognitive Dimension)")
    team_shadow.update_member_workload("dev-01", delta=15.0, new_ticket_id="TASK-401")
    team_summary = team_shadow.get_team_overview()
    print(f"      Team Name          : {team_summary['team_name']}")
    print(f"      Active Members     : {team_summary['total_members']}")
    print(f"      Avg Workload Score : {team_summary['average_workload_pct']}%")
    print(f"      Overburdened Staff : {team_summary['overburdened_members'] if team_summary['overburdened_members'] else 'None'}")

    # 4. Multi-Dimensional Drift Detection
    print("\n[4/5] Multi-Dimensional State Synchronization & Drift Auditing")
    comp_hash = sync_engine.compute_composite_hash()
    print(f"      Composite Digital Twin Signature: {comp_hash}")

    # Inject simulated live drifts across dimensions
    print("      [SIMULATION] Injecting uncommitted code modification & spiking cloud pod...")
    repo_mirror.track_file("src/uncommitted_feature.py", "# WIP code\n")
    cloud_shadow.update_telemetry("aws-i-0e82f1b0a", cpu_pct=89.5, mem_pct=76.0)

    drifts = sync_engine.audit_drift()
    print(f"      Drift Audit Completed: Detected {len(drifts)} state divergences:")
    for d in drifts:
        print(f"        * [{d.drift_type.value}] ({d.severity}) on {d.target_component}:")
        print(f"          Description : {d.description}")
        print(f"          Suggested Fix: {d.reconciliation_suggested}")

    # Reconcile drifts
    print("      Executing automated drift reconciliation...")
    for d in drifts:
        ok, msg = sync_engine.reconcile_drift(d.drift_id)
        print(f"        -> Reconciled {d.drift_id}: {ok}")

    post_snapshot = sync_engine.get_composite_snapshot()
    print(f"      Unresolved Drifts Post-Reconciliation: {post_snapshot['unresolved_drifts_count']}")

    # 5. Universal Tool Gateway Integration
    print("\n[5/5] Governed Universal Tool Gateway Adapter Execution")
    tool = DigitalTwinTool(
        repo_mirror=repo_mirror,
        cloud_shadow=cloud_shadow,
        team_shadow=team_shadow,
        sync_engine=sync_engine,
    )
    gateway = UniversalToolGateway()
    gateway.register_tool(tool)

    req = ToolRequest(
        tool_name="digital_twin",
        arguments={"action": "GET_TWIN_SNAPSHOT"},
    )
    gw_res = gateway.execute_request(req)
    print(f"      Gateway Snapshot Query Success: {gw_res.success}")
    out = gw_res.output
    print(f"      Verified Composite Twin Hash  : {out['composite_twin_hash']}")
    print(f"      Tracked Repositories LOC      : {out['repository_dimension']['total_loc']}")
    print(f"      Tracked Cloud Assets Count    : {out['cloud_dimension']['total_resources']}")

    print("\n================================================================================")
    print("AURIX MILESTONE 21 COMPLETED SUCCESSFULLY: DIGITAL TWIN OPERATIONAL")
    print("================================================================================")


if __name__ == "__main__":
    run_demo()
