"""Unit tests for Milestone 42 (Global Distributed Swarm Coordination)
and Milestone 43 (Autonomous Enterprise Operations Mesh).
"""

import pytest

from aurix.globalswarm.mesh_coordinator import (
    GlobalMeshCoordinator,
    RegionZone,
    NodeRole,
    NodeStatus,
    SwarmNode,
    SwarmTask,
)
from aurix.globalswarm.quorum_state import (
    QuorumStateReplicator,
)
from aurix.enterprise.ops_mesh import (
    AutonomousEnterpriseOpsMesh,
    EnterpriseTenant,
    TenantTier,
    SLAParameter,
)
from aurix.enterprise.autonomous_governance import (
    AutonomousGovernanceEngine,
    ComplianceStandard,
    InterOrgContract,
)
from aurix.tools.globalswarm_tool import AurixGlobalSwarmTool
from aurix.tools.enterprise_ops_tool import AurixEnterpriseOpsTool
from aurix.tools.base import ToolRequest


def test_global_mesh_coordinator_scheduling_and_failover():
    """Verifies multi-region registration, latency-aware scheduling, and failure detection."""
    coordinator = GlobalMeshCoordinator("test-global-coordinator")

    n1 = SwarmNode("node-us", RegionZone.US_EAST_1, NodeRole.LEADER, 10000.0)
    n2 = SwarmNode("node-eu", RegionZone.EU_CENTRAL_1, NodeRole.COORDINATOR, 8000.0)
    n3 = SwarmNode("node-ap", RegionZone.AP_SOUTHEAST_1, NodeRole.COMPUTE_WORKER, 6000.0)

    coordinator.register_node(n1)
    coordinator.register_node(n2)
    coordinator.register_node(n3)

    # Schedule task with preference for EU region
    task = SwarmTask(
        task_id="task-eu-analytics",
        required_mips=1500.0,
        preferred_region=RegionZone.EU_CENTRAL_1,
        max_latency_ms=100.0,
    )

    sched_res = coordinator.schedule_task(task)
    assert sched_res["scheduled"] is True
    assert sched_res["assigned_node_id"] == "node-eu"
    assert sched_res["assigned_region"] == RegionZone.EU_CENTRAL_1.value

    # Check topology
    topo = coordinator.get_mesh_topology()
    assert topo["total_nodes"] == 3
    assert topo["allocated_load_mips"] == 1500.0

    # Simulate heartbeat and timeout failure detection
    coordinator.record_heartbeat("node-us", load_delta=500.0)
    # Force older heartbeat on node-ap
    n3.last_heartbeat -= 100.0
    failed = coordinator.detect_failures(timeout_seconds=30.0)
    assert "node-ap" in failed
    assert n3.status == NodeStatus.DISCONNECTED


def test_quorum_state_replication_and_split_brain_resistance():
    """Verifies Raft-style quorum consensus, leader enforcement, and log integrity."""
    replicator = QuorumStateReplicator("test-swarm-cluster")
    nodes = ["node-lead", "node-voter-1", "node-voter-2", "node-voter-3", "node-voter-4"]
    replicator.set_cluster_membership(nodes, leader_id="node-lead")

    assert replicator.quorum_size == 3  # floor(5 / 2) + 1

    # Non-leader proposal should be rejected
    rejected_non_leader = replicator.propose_state_change(
        key="param_x",
        value=100,
        proposing_node_id="node-voter-1",
    )
    assert rejected_non_leader["committed"] is False
    assert rejected_non_leader["status"] == "REJECTED_NON_LEADER"

    # Leader proposal without quorum votes should be rejected
    rejected_no_quorum = replicator.propose_state_change(
        key="param_y",
        value=200,
        proposing_node_id="node-lead",
        acknowledging_nodes=["node-lead"],  # Only 1 vote
    )
    assert rejected_no_quorum["committed"] is False
    assert rejected_no_quorum["status"] == "REJECTED_NO_QUORUM"

    # Leader proposal with majority quorum (3 votes) should succeed
    committed_res = replicator.propose_state_change(
        key="param_consensus_v1",
        value="ACTIVE",
        proposing_node_id="node-lead",
        acknowledging_nodes=["node-lead", "node-voter-1", "node-voter-2"],
    )
    assert committed_res["committed"] is True
    assert committed_res["status"] == "COMMITTED_QUORUM_SATISFIED"
    assert replicator.get_state("param_consensus_v1") == "ACTIVE"

    # Verify cryptographic chained hash integrity
    intact, count = replicator.verify_log_integrity()
    assert intact is True
    assert count == 1


def test_autonomous_enterprise_ops_mesh_sla_and_remediation():
    """Verifies multi-tenant SLA auditing and automated self-healing remediation."""
    mesh = AutonomousEnterpriseOpsMesh("test-enterprise-mesh")

    tenant = EnterpriseTenant(
        tenant_id="tenant-acme",
        organization_name="Acme Global Industries",
        tier=TenantTier.ENTERPRISE_PLATINUM,
        sla_target=SLAParameter(
            min_availability_pct=99.99,
            max_p99_latency_ms=45.0,
            max_error_rate_pct=0.02,
        ),
        active_pods=8,
    )
    mesh.register_tenant(tenant)

    # Telemetry with latency breach (75ms > 45ms target)
    mesh.record_telemetry(
        tenant_id="tenant-acme",
        availability_pct=99.99,
        p99_latency_ms=75.0,
        error_rate_pct=0.005,
        compliance_score=100.0,
    )

    health = mesh.evaluate_sla_health("tenant-acme")
    assert health["sla_compliant"] is False
    assert health["breach_count"] == 1
    assert health["breaches"][0]["metric"] == "p99_latency"

    # Trigger autonomous remediation
    rem_res = mesh.trigger_autonomous_remediation("tenant-acme", "p99_latency")
    assert rem_res["remediation_applied"] is True
    assert rem_res["action_taken"] == "ELASTIC_HORIZONTAL_SCALE_UP"
    assert rem_res["current_pods"] == 13

    # Post-remediation health should now pass
    post_health = mesh.evaluate_sla_health("tenant-acme")
    assert post_health["sla_compliant"] is True


def test_autonomous_governance_and_cross_org_contracts():
    """Verifies multi-standard compliance checks and cross-tenant contract enforcement."""
    gov = AutonomousGovernanceEngine("test-governance-engine")

    contract = InterOrgContract(
        contract_id="contract-test-01",
        source_tenant_id="tenant-source",
        target_tenant_id="tenant-dest",
        governing_standards=[ComplianceStandard.SOC2_TYPE2],
        max_payload_size_mb=50.0,
        allowed_jurisdictions=["US", "EU"],
        require_encryption=True,
    )
    gov.register_contract(contract)

    # Compliance audit: SOC 2 passing
    audit_pass = gov.audit_compliance(
        tenant_id="tenant-source",
        standard=ComplianceStandard.SOC2_TYPE2,
        evidence={"audit_logs_enabled": True, "encryption_at_rest": True},
    )
    assert audit_pass["compliant"] is True
    assert audit_pass["compliance_score"] == 100.0

    # Compliance audit: SOC 2 failing when audit logging is off
    audit_fail = gov.audit_compliance(
        tenant_id="tenant-source",
        standard=ComplianceStandard.SOC2_TYPE2,
        evidence={"audit_logs_enabled": False, "encryption_at_rest": True},
    )
    assert audit_fail["compliant"] is False
    assert len(audit_fail["findings"]) > 0

    # Cross-org transfer authorization: valid
    auth_valid = gov.authorize_cross_org_transfer(
        contract_id="contract-test-01",
        payload_size_mb=25.0,
        target_jurisdiction="EU",
        encrypted=True,
    )
    assert auth_valid["authorized"] is True
    assert "transfer_authorization_token" in auth_valid

    # Cross-org transfer authorization: invalid (disallowed jurisdiction)
    auth_invalid_jurisdiction = gov.authorize_cross_org_transfer(
        contract_id="contract-test-01",
        payload_size_mb=25.0,
        target_jurisdiction="UNAPPROVED_REGION",
        encrypted=True,
    )
    assert auth_invalid_jurisdiction["authorized"] is False

    # Cross-org transfer authorization: invalid (payload exceeded)
    auth_invalid_size = gov.authorize_cross_org_transfer(
        contract_id="contract-test-01",
        payload_size_mb=100.0,
        target_jurisdiction="US",
        encrypted=True,
    )
    assert auth_invalid_size["authorized"] is False


def test_universal_tool_gateway_globalswarm_and_enterprise_adapters():
    """Verifies Universal Tool Gateway execution for globalswarm_core and enterprise_ops_core."""
    # Test M42 Tool
    swarm_tool = AurixGlobalSwarmTool()

    # Dry-run
    dry_req = ToolRequest(tool_name="globalswarm_core", arguments={"action": "audit_mesh"}, dry_run=True)
    dry_res = swarm_tool.execute(dry_req)
    assert dry_res.success is True
    assert dry_res.output["status"] == "DRY_RUN_PERMITTED"

    # Schedule task
    sched_req = ToolRequest(
        tool_name="globalswarm_core",
        arguments={
            "action": "schedule_task",
            "task_id": "task-gw-01",
            "required_mips": 2000.0,
            "preferred_region": RegionZone.US_EAST_1.value,
        },
    )
    sched_res = swarm_tool.execute(sched_req)
    assert sched_res.success is True
    assert sched_res.output["scheduled"] is True

    # Audit mesh
    audit_req = ToolRequest(tool_name="globalswarm_core", arguments={"action": "audit_mesh"})
    audit_res = swarm_tool.execute(audit_req)
    assert audit_res.success is True
    assert audit_res.output["total_nodes"] >= 5

    # Test M43 Tool
    ops_tool = AurixEnterpriseOpsTool()

    # Dry-run
    ops_dry_req = ToolRequest(tool_name="enterprise_ops_core", arguments={"action": "evaluate_sla"}, dry_run=True)
    ops_dry_res = ops_tool.execute(ops_dry_req)
    assert ops_dry_res.success is True

    # Evaluate SLA
    eval_req = ToolRequest(
        tool_name="enterprise_ops_core",
        arguments={"action": "evaluate_sla", "tenant_id": "tenant-aurix-fintech"},
    )
    eval_res = ops_tool.execute(eval_req)
    assert eval_res.success is True
    assert eval_res.output["tenant_id"] == "tenant-aurix-fintech"

    # Authorize Transfer
    xfer_req = ToolRequest(
        tool_name="enterprise_ops_core",
        arguments={
            "action": "authorize_transfer",
            "contract_id": "contract-fintech-biomed-001",
            "payload_size_mb": 40.0,
            "target_jurisdiction": "US",
        },
    )
    xfer_res = ops_tool.execute(xfer_req)
    assert xfer_res.success is True
    assert xfer_res.output["authorized"] is True
