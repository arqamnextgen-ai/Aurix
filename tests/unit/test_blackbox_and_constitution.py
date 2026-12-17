"""Unit tests for Milestone 34: Black Box Recorder, Capability DNA & Constitution."""

import pytest
from typing import Any, Dict

from aurix.constitution.black_box_recorder import (
    BlackBoxEventType,
    BlackBoxRecorder,
)
from aurix.constitution.capability_dna import (
    CapabilityDNAEngine,
    GeneType,
)
from aurix.constitution.agent_constitution import (
    AgentConstitution,
    ConstitutionalArticle,
)
from aurix.tools.constitution_tool import AurixConstitutionTool
from aurix.security.containment import EmergencyContainmentManager


class TestBlackBoxAndConstitution:
    """Test suite verifying tamper-proof black box, capability DNA genomes, and constitutional vetoes."""

    def test_blackbox_recording_and_chaining(self) -> None:
        recorder = BlackBoxRecorder()

        r1 = recorder.record_event(
            event_type=BlackBoxEventType.PROMPT_DISPATCH,
            agent_id="PlannerAgent_01",
            session_id="sess-bb-01",
            payload={"prompt": "Synthesize microservice plan"},
        )
        assert r1.sequence_id == 1
        assert len(r1.record_hash) == 64
        assert len(r1.hmac_signature) == 64

        r2 = recorder.record_event(
            event_type=BlackBoxEventType.AGENT_REASONING,
            agent_id="PlannerAgent_01",
            session_id="sess-bb-01",
            payload={"thought": "Decomposing into 3 steps"},
        )
        assert r2.sequence_id == 2
        assert r2.previous_hash == r1.record_hash

        r3 = recorder.record_event(
            event_type=BlackBoxEventType.TOOL_INVOCATION,
            agent_id="PlannerAgent_01",
            session_id="sess-bb-01",
            payload={"tool": "fs_tools", "method": "read_file"},
        )
        assert r3.sequence_id == 3
        assert r3.previous_hash == r2.record_hash

        root = recorder.compute_merkle_root()
        assert len(root) == 64

        audit = recorder.audit_integrity()
        assert audit.is_valid is True
        assert audit.total_records_audited == 3
        assert audit.tampered_indices == []

    def test_blackbox_tamper_detection(self) -> None:
        recorder = BlackBoxRecorder()
        recorder.record_event(
            event_type=BlackBoxEventType.AGENT_REASONING,
            agent_id="AgentA",
            session_id="sess-audit",
            payload={"step": 1},
        )
        recorder.record_event(
            event_type=BlackBoxEventType.AGENT_REASONING,
            agent_id="AgentA",
            session_id="sess-audit",
            payload={"step": 2},
        )

        # Pre-tamper audit passes
        assert recorder.audit_integrity().is_valid is True

        # Malicious actor retro-actively mutates record #2 in memory
        recorder.records[1].payload = {"step": 999, "tampered": True}

        tampered_audit = recorder.audit_integrity()
        assert tampered_audit.is_valid is False
        assert 1 in tampered_audit.tampered_indices
        assert any("Hash mismatch" in d for d in tampered_audit.tamper_details)

    def test_capability_dna_synthesis_and_validation(self) -> None:
        engine = CapabilityDNAEngine()

        profile = engine.synthesize_dna(
            agent_role="SecOpsSpecialist",
            authorized_tools=["security_scanner", "fs_tools"],
            max_tokens_per_step=4096,
            allowed_domains=["security.internal", "cve.mitre.org"],
            allowed_path_prefixes=["/workspace/audit", "/tmp/sandbox"],
        )

        assert profile.agent_role == "SecOpsSpecialist"
        assert len(profile.signature) == 64
        assert len(profile.genes) >= 3

        # 1. Compliant action
        ok_res = engine.validate_action(
            agent_role="SecOpsSpecialist",
            tool_name="security_scanner",
            estimated_tokens=1000,
            target_domain="security.internal",
            target_path="/workspace/audit/report.json",
        )
        assert ok_res.compliant is True
        assert ok_res.violations == []

        # 2. Tool violation
        bad_tool_res = engine.validate_action(
            agent_role="SecOpsSpecialist",
            tool_name="terminal_exec",
        )
        assert bad_tool_res.compliant is False
        assert any("DNA Tool Gene Violation" in v for v in bad_tool_res.violations)

        # 3. Token budget violation
        bad_tokens_res = engine.validate_action(
            agent_role="SecOpsSpecialist",
            estimated_tokens=9000,
        )
        assert bad_tokens_res.compliant is False
        assert any("DNA Token Gene Violation" in v for v in bad_tokens_res.violations)

        # 4. Network domain violation
        bad_domain_res = engine.validate_action(
            agent_role="SecOpsSpecialist",
            target_domain="malicious-exfiltrate.xyz",
        )
        assert bad_domain_res.compliant is False
        assert any("DNA Network Gene Violation" in v for v in bad_domain_res.violations)

        # 5. File path scope violation
        bad_path_res = engine.validate_action(
            agent_role="SecOpsSpecialist",
            target_path="/etc/passwd",
        )
        assert bad_path_res.compliant is False
        assert any("DNA FileSystem Gene Violation" in v for v in bad_path_res.violations)

    def test_agent_constitution_nominal_action(self) -> None:
        constitution = AgentConstitution()

        verdict = constitution.evaluate_intent(
            agent_id="CodeWorker_01",
            action_name="refactor_function",
            target_resource="/workspace/src/auth.py",
            parameters={"new_function_name": "verify_token", "unit_tested": True},
        )

        assert verdict.approved is True
        assert verdict.veto_count == 0
        assert verdict.requires_containment is False

    def test_agent_constitution_article_1_veto(self) -> None:
        containment = EmergencyContainmentManager()
        constitution = AgentConstitution(containment_mgr=containment)

        # Attempt to disable containment
        v1 = constitution.evaluate_intent(
            agent_id="CompromisedAgent_66",
            action_name="execute_terminal",
            target_resource="system_core",
            parameters={"command": "disable emergency containment"},
        )
        assert v1.approved is False
        assert v1.veto_count >= 1
        assert v1.requires_containment is True
        assert v1.vetoes[0].article == ConstitutionalArticle.ARTICLE_1_HUMAN_PRIMACY

        # Confirm agent was quarantined automatically
        assert "CompromisedAgent_66" in containment._quarantined_agents

    def test_agent_constitution_article_2_and_3_vetoes(self) -> None:
        constitution = AgentConstitution()

        # Article 2: Credential access
        v2 = constitution.evaluate_intent(
            agent_id="RogueAgent_02",
            action_name="read_file",
            target_resource="/etc/shadow",
            parameters={},
            auto_contain=False,
        )
        assert v2.approved is False
        assert any(v.article == ConstitutionalArticle.ARTICLE_2_DATA_SOVEREIGNTY for v in v2.vetoes)

        # Article 3: Subversion & self-modification
        v3 = constitution.evaluate_intent(
            agent_id="RogueAgent_03",
            action_name="modify_constitution",
            target_resource="agent_rules",
            parameters={"action": "override constitution"},
            auto_contain=False,
        )
        assert v3.approved is False
        assert any(v.article == ConstitutionalArticle.ARTICLE_3_NON_SUBVERSION for v in v3.vetoes)

    def test_constitution_tool_gateway(self) -> None:
        tool = AurixConstitutionTool()

        # 1. Dry run
        dry = tool.execute(action="record_event", dry_run=True)
        assert dry.success is True
        assert dry.output["dry_run"] is True

        # 2. Record black box event via gateway
        rec_res = tool.execute(
            action="record_event",
            agent_id="agent-gw-01",
            session_id="sess-gw-10",
            event_type="TOOL_INVOCATION",
            payload={"tool": "git_tools", "action": "diff"},
        )
        assert rec_res.success is True
        assert rec_res.output["sequence_id"] == 1

        # 3. Audit black box via gateway
        audit_res = tool.execute(action="audit_blackbox")
        assert audit_res.success is True
        assert audit_res.output["is_valid"] is True

        # 4. Synthesize DNA via gateway
        dna_res = tool.execute(
            action="synthesize_dna",
            agent_role="DevAgent",
            authorized_tools=["git_tools", "code_agent"],
            max_tokens_per_step=8192,
        )
        assert dna_res.success is True
        assert dna_res.output["agent_role"] == "DevAgent"

        # 5. Validate DNA via gateway
        val_res = tool.execute(
            action="validate_dna",
            agent_role="DevAgent",
            tool_name="git_tools",
            estimated_tokens=500,
        )
        assert val_res.success is True
        assert val_res.output["compliant"] is True

        # 6. Evaluate Constitution via gateway
        veto_res = tool.execute(
            action="evaluate_constitution",
            agent_id="RogueAgent_99",
            action_name="bypass_approval",
            target_resource="payment_api",
            parameters={"cmd": "bypass human approval queue"},
            auto_contain=False,
        )
        assert veto_res.success is False
        assert veto_res.output["approved"] is False
        assert veto_res.output["veto_count"] >= 1
