"""Unit tests for Aurix Security, Firewall, Risk Classification, and Containment."""

import pytest
import tempfile
from pathlib import Path
from aurix.security.risk_tiers import RiskTier
from aurix.security.firewall import AgentFirewall, FirewallViolationError
from aurix.security.approval_queue import HumanApprovalQueue, ApprovalStatus
from aurix.security.containment import EmergencyContainmentManager, EmergencyContainmentError
from aurix.security.policy_engine import PolicyEngine, PermissionDeniedError


def test_risk_tiers_classification():
    assert RiskTier.LOW.allows_autonomous_execution
    assert not RiskTier.LOW.requires_human_approval
    assert RiskTier.HIGH.requires_human_approval
    assert not RiskTier.HIGH.allows_autonomous_execution
    assert RiskTier.CRITICAL.requires_human_approval


def test_firewall_path_jailing():
    with tempfile.TemporaryDirectory() as tmp_dir:
        firewall = AgentFirewall(allowed_root=tmp_dir)

        # Valid path inside root
        valid_path = Path(tmp_dir) / "sub" / "file.py"
        assert firewall.validate_file_path(str(valid_path)) == valid_path.resolve()

        # Path traversal escape attempt
        escape_path = Path(tmp_dir) / ".." / "secret.txt"
        with pytest.raises(FirewallViolationError, match="resolves outside allowed workspace root"):
            firewall.validate_file_path(str(escape_path))

        # Forbidden system path attempt
        with pytest.raises(FirewallViolationError, match="targets forbidden system or credential directory"):
            firewall.validate_file_path("C:\\Windows\\System32\\cmd.exe")


def test_firewall_secret_masking():
    firewall = AgentFirewall()
    params = {
        "text": "Using secret token: api_key='sk-1234567890abcdef1234567890abcdef' for auth.",
        "nested": {"key": "ghp_123456789012345678901234567890123456"}
    }
    cleaned = firewall.sanitize_parameters(params)
    assert "[REDACTED_SECRET]" in cleaned["text"]
    assert "[REDACTED_SECRET]" in cleaned["nested"]["key"]
    assert "sk-1234567890abcdef" not in cleaned["text"]


def test_policy_engine_permission_check():
    engine = PolicyEngine()
    
    # Denied: tool not in allowed set
    with pytest.raises(PermissionDeniedError, match="not granted permission"):
        engine.authorize_action(
            agent_id="agent-01",
            tool_name="delete_file",
            parameters={"path": "test.txt"},
            allowed_tools={"read_file"}
        )


def test_policy_engine_high_risk_requires_approval():
    queue = HumanApprovalQueue()
    engine = PolicyEngine(approval_queue=queue)

    # Invoking a high-risk tool without pre-approval should queue and raise PermissionDeniedError
    with pytest.raises(PermissionDeniedError, match="requires human approval"):
        engine.authorize_action(
            agent_id="agent-01",
            tool_name="git_push",
            parameters={"branch": "main"},
            allowed_tools={"git_push"}
        )

    # Verify item was added to pending approval queue
    pending = queue.get_pending()
    assert len(pending) == 1
    req_id = next(iter(pending.keys()))
    
    # Approve the request
    queue.approve(req_id, approver_id="founder")

    # Now authorizing with the approved request ID succeeds
    sanitized = engine.authorize_action(
        agent_id="agent-01",
        tool_name="git_push",
        parameters={"branch": "main"},
        allowed_tools={"git_push"},
        override_approval_request_id=req_id
    )
    assert sanitized["branch"] == "main"


def test_emergency_containment():
    containment = EmergencyContainmentManager.get_instance()
    containment.reset_for_testing()

    try:
        # Initially operational
        containment.assert_operational()

        # Engage global containment
        containment.engage_global_containment(reason="Rogue agent detected", admin_id="founder")

        with pytest.raises(EmergencyContainmentError, match="Global emergency containment is ACTIVE"):
            containment.assert_operational()

        # Release containment
        containment.release_global_containment(reason="Threat resolved", admin_id="founder")
        containment.assert_operational()

        # Quarantine specific agent
        containment.quarantine_agent("bad-agent-07", reason="suspicious activity")
        with pytest.raises(EmergencyContainmentError, match="quarantined under containment"):
            containment.assert_operational(agent_id="bad-agent-07")
        # Other agents still allowed
        containment.assert_operational(agent_id="good-agent-01")

    finally:
        containment.reset_for_testing()
