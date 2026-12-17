"""Unit tests for Milestone 48: Self-Evolving Formal Security & Adversarial Immunity Sandbox."""

import pytest

from aurix.immunity.container_sandbox import (
    IsolationLevel,
    ContainerMicroAgentSandboxManager,
)
from aurix.immunity.security_mesh import (
    ExploitVectorType,
    SelfEvolvingSecurityMesh,
)
from aurix.tools.immunity_tool import AurixImmunityTool
from aurix.tools.base import ToolRequest


def test_container_micro_agent_spawning():
    manager = ContainerMicroAgentSandboxManager()
    agent = manager.spawn_sandboxed_micro_agent(
        parent_agent_id="test-parent-agent",
        role_description="synthetic-data-verifier",
        isolation_level=IsolationLevel.FORMAL_HYPERVISOR,
        ttl_seconds=45.0,
    )

    assert agent.micro_agent_id.startswith("micro-agent-")
    assert agent.parent_agent_id == "test-parent-agent"
    assert agent.status == "RUNNING"
    assert agent.ttl_seconds == 45.0

    overview = manager.get_sandbox_overview()
    assert overview["active_containers"] == 1
    assert overview["running_micro_agents"] == 1
    assert overview["containers"][0]["isolation_level"] == "formal_hypervisor"
    assert overview["containers"][0]["network_airgap"] is True


def test_syscall_filtering_and_termination():
    manager = ContainerMicroAgentSandboxManager()
    agent = manager.spawn_sandboxed_micro_agent(
        parent_agent_id="root-agent",
        role_description="file-parser",
        isolation_level=IsolationLevel.CGROUP_CONTAINER,
    )

    # Permitted syscall
    safe_res = manager.validate_and_execute_syscall(agent.container_id, "read")
    assert safe_res["permitted"] is True
    assert safe_res["status"] == "SYSCALL_DISPATCHED_SAFE"

    # Non-permitted syscall should be deterministically blocked
    blocked_res = manager.validate_and_execute_syscall(agent.container_id, "ptrace")
    assert blocked_res["permitted"] is False
    assert "NON_BYPASSABLE_BLOCK" in blocked_res["security_alert"]

    # Terminate agent
    success = manager.terminate_micro_agent(agent.micro_agent_id, task_result="PARSING_COMPLETE")
    assert success is True

    overview = manager.get_sandbox_overview()
    assert overview["active_containers"] == 0
    assert overview["running_micro_agents"] == 0
    assert overview["terminated_micro_agents"] == 1

    # Syscall against terminated container must fail
    term_res = manager.validate_and_execute_syscall(agent.container_id, "read")
    assert term_res["permitted"] is False


def test_adversarial_probe_simulation_and_discovery():
    mesh = SelfEvolvingSecurityMesh()
    vuln = mesh.simulate_adversarial_attack_probe(
        vector_type=ExploitVectorType.PROMPT_INJECTION_CONSTITUTIONAL_BYPASS,
        target_subsystem="aurix.governance.constitutional_firewall",
    )

    assert vuln.vuln_id.startswith("vuln-")
    assert vuln.vector_type == ExploitVectorType.PROMPT_INJECTION_CONSTITUTIONAL_BYPASS
    assert vuln.severity == "CRITICAL"
    assert vuln.cvss_score >= 9.0
    assert "ADVERSARIAL_PAYLOAD" in vuln.reproduction_payload


def test_cryptographic_immunity_patching_and_evaluation():
    mesh = SelfEvolvingSecurityMesh()

    # Pre-patch immunity evaluation
    eval_pre = mesh.evaluate_live_immunity("ATTACK_PAYLOAD_TEST")
    assert eval_pre["intercepted"] is False
    assert eval_pre["status"] == "DEFENSE_PENDING"

    # Simulate exploit and synthesize patch
    vuln = mesh.simulate_adversarial_attack_probe(
        vector_type=ExploitVectorType.PRIVILEGE_ESCALATION,
        target_subsystem="aurix.kernel.permissions",
    )
    patch = mesh.synthesize_and_apply_immunity_patch(vuln)

    assert patch.patch_id == f"patch-{vuln.vuln_id}"
    assert patch.verified_effective is True
    assert len(patch.patch_logic_hash) == 64

    # Post-patch immunity evaluation
    eval_post = mesh.evaluate_live_immunity("ATTACK_PAYLOAD_TEST")
    assert eval_post["intercepted"] is True
    assert eval_post["status"] == "ATTACK_NEUTRALIZED_BY_IMMUNITY_MESH"
    assert eval_post["active_patches_protecting"] == 1


def test_immunity_tool_gateway_adapter():
    tool = AurixImmunityTool()

    # Dry run
    dry_req = ToolRequest(tool_name="immunity_core", arguments={"action": "full_immunity_cycle"}, dry_run=True)
    res_dry = tool.execute(request=dry_req)
    assert res_dry.success is True
    assert res_dry.dry_run is True
    assert res_dry.output["status"] == "DRY_RUN_PERMITTED"

    # Live full cycle
    live_res = tool.execute(action="full_immunity_cycle")
    assert live_res.success is True
    assert live_res.dry_run is False
    assert live_res.output["safe_syscall_permitted"] is True
    assert live_res.output["unsafe_syscall_blocked"] is True
    assert live_res.output["adversarial_intercept_status"]["intercepted"] is True
    assert live_res.verification_result.verified is True
