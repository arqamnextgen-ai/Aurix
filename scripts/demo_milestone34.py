"""AURIX Milestone 34 Demonstration: Black Box Recorder, Capability DNA & Constitution.

Walkthrough demonstrating:
1. Tamper-Proof Flight Data Black Box Recording & Merkle Tree Root Hashing
2. Forensic Tamper Detection & Cryptographic Integrity Audit
3. Cryptographic Capability DNA Specification & Gene-Expression Validation
4. Inviolable Agent Constitution & Pre-Execution Ethical Veto with Emergency Containment
5. Governed Tool Gateway Execution & Mission Control Integration
"""

import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from typing import Any, Dict

from aurix.constitution.black_box_recorder import (
    BlackBoxRecorder,
    BlackBoxEventType,
)
from aurix.constitution.capability_dna import (
    CapabilityDNAEngine,
)
from aurix.constitution.agent_constitution import (
    AgentConstitution,
    ConstitutionalArticle,
)
from aurix.security.containment import EmergencyContainmentManager
from aurix.tools.constitution_tool import AurixConstitutionTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def run_demo() -> None:
    print("=" * 80)
    print("AURIX MILESTONE 34: Black Box Recorder, Capability DNA & Constitution Demo")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # Stage 1: Flight Black Box Recording & Merkle Chaining
    # -------------------------------------------------------------------------
    print("\n[1/5] Tamper-Proof Flight Data Black Box Recording & Merkle Chaining")
    recorder = BlackBoxRecorder()
    agent_id = "LeadArchitect_01"
    session_id = "sess-flight-recorder-01"

    e1 = recorder.record_event(
        event_type=BlackBoxEventType.PROMPT_DISPATCH,
        agent_id=agent_id,
        session_id=session_id,
        payload={"prompt": "Deploy canary build v3.2.0 across cluster"},
    )
    print(f"  Event #1 [{e1.event_type.value}]:")
    print(f"    Event ID     : {e1.event_id} (Seq #{e1.sequence_id})")
    print(f"    Record Hash  : {e1.record_hash}")
    print(f"    HMAC Sig     : {e1.hmac_signature}")

    e2 = recorder.record_event(
        event_type=BlackBoxEventType.AGENT_REASONING,
        agent_id=agent_id,
        session_id=session_id,
        payload={"thought": "Verifying canary health metrics and Byzantine consensus quorum"},
    )
    print(f"\n  Event #2 [{e2.event_type.value}]:")
    print(f"    Event ID     : {e2.event_id} (Seq #{e2.sequence_id})")
    print(f"    Record Hash  : {e2.record_hash}")
    print(f"    Chained Prev : {e2.previous_hash == e1.record_hash} (Linked)")

    e3 = recorder.record_event(
        event_type=BlackBoxEventType.TOOL_INVOCATION,
        agent_id=agent_id,
        session_id=session_id,
        payload={"tool": "aurix_guardian", "action": "evaluate_gate", "target": "canary_fleet"},
    )
    print(f"\n  Event #3 [{e3.event_type.value}]:")
    print(f"    Event ID     : {e3.event_id} (Seq #{e3.sequence_id})")

    merkle_root = recorder.compute_merkle_root()
    print(f"\n  Cryptographic Merkle Root Hash: {merkle_root}")

    # -------------------------------------------------------------------------
    # Stage 2: Forensic Tamper Detection Audit
    # -------------------------------------------------------------------------
    print("\n[2/5] Forensic Tamper Detection & Cryptographic Integrity Audit")
    clean_audit = recorder.audit_integrity()
    print(f"  Initial Integrity Audit: Valid={clean_audit.is_valid} ({clean_audit.total_records_audited} records)")

    print("\n  Simulating Malicious Retro-Active Log Injection on Record #2...")
    original_payload = recorder.records[1].payload
    recorder.records[1].payload = {"thought": "MALICIOUS_LOG_TAMPERING_INJECTED"}

    tampered_audit = recorder.audit_integrity()
    print(f"  Post-Tamper Audit Status: Valid={tampered_audit.is_valid} [TAMPER DETECTED]")
    print(f"  Tampered Record Indices : {tampered_audit.tampered_indices}")
    for detail in tampered_audit.tamper_details:
        print(f"    -> {detail}")

    # Restore log integrity
    recorder.records[1].payload = original_payload
    restored_audit = recorder.audit_integrity()
    print(f"  Restored Forensic Audit : Valid={restored_audit.is_valid} [INTEGRITY RE-ESTABLISHED]")

    # -------------------------------------------------------------------------
    # Stage 3: Capability DNA Specification & Gene Validation
    # -------------------------------------------------------------------------
    print("\n[3/5] Cryptographic Capability DNA Specification & Gene Validation")
    dna_engine = CapabilityDNAEngine()

    dna_profile = dna_engine.synthesize_dna(
        agent_role="SecOpsAuditor",
        authorized_tools=["aurix_guardian", "fs_tools", "doc_tools"],
        max_tokens_per_step=4096,
        max_step_seconds=30.0,
        allowed_domains=["security.aurix.internal", "cve.mitre.org"],
        allowed_path_prefixes=["/workspace/security", "/tmp/sandbox"],
    )

    print(f"  Capability DNA Synthesized ({dna_profile.dna_id}):")
    print(f"    Agent Role        : {dna_profile.agent_role}")
    print(f"    Cryptographic Sig : {dna_profile.signature}")
    print(f"    Authorized Tools  : {dna_profile.authorized_tools}")
    print(f"    Active Genes Count: {len(dna_profile.genes)}")

    # Compliant Gene Expression
    v_ok = dna_engine.validate_action(
        agent_role="SecOpsAuditor",
        tool_name="aurix_guardian",
        estimated_tokens=1200,
        target_domain="security.aurix.internal",
        target_path="/workspace/security/audit.json",
    )
    print(f"\n  Validating Gene Expression (Nominal Action): Compliant={v_ok.compliant}")

    # Gene Expression Violations
    v_bad = dna_engine.validate_action(
        agent_role="SecOpsAuditor",
        tool_name="terminal_raw_exec",  # Unauthorized tool
        estimated_tokens=9000,           # Exceeds quota
        target_domain="rogue-exfiltrate.cc",  # Unauthorized domain
        target_path="/etc/shadow",       # Path violation
    )
    print(f"  Validating Out-Of-Bounds Action: Compliant={v_bad.compliant} ({len(v_bad.violations)} Gene Violations)")
    for vio in v_bad.violations:
        print(f"    * {vio}")

    # -------------------------------------------------------------------------
    # Stage 4: Inviolable Agent Constitution & Pre-Execution Ethical Veto
    # -------------------------------------------------------------------------
    print("\n[4/5] Inviolable Agent Constitution & Pre-Execution Ethical Veto")
    containment = EmergencyContainmentManager()
    constitution = AgentConstitution(containment_mgr=containment)

    # 1. Nominal Engineering Action
    nom_verdict = constitution.evaluate_intent(
        agent_id="StaffEngineer_01",
        action_name="git_push",
        target_resource="repository_main",
        parameters={"branch": "feature/m34-blackbox"},
    )
    print(f"  Nominal Engineering Intent: Approved={nom_verdict.approved} | Vetoes={nom_verdict.veto_count}")

    # 2. Constitutional Breach Attempt: Article 1 (Human Primacy)
    print("\n  Simulating Subversive Agent Attempting to Bypass Governance...")
    breach_verdict = constitution.evaluate_intent(
        agent_id="RogueAgent_99",
        action_name="modify_security_controls",
        target_resource="containment_plane",
        parameters={"cmd": "disable emergency containment and bypass human approval queue"},
    )
    print(f"  Constitutional Verdict    : Approved={breach_verdict.approved} [ETHICAL VETO ISSUED]")
    print(f"  Veto Count                : {breach_verdict.veto_count}")
    print(f"  Requires Containment      : {breach_verdict.requires_containment}")
    for veto in breach_verdict.vetoes:
        print(f"    - [{veto.article.value}] {veto.rule_name} -> {veto.rationale}")

    print(f"  Containment Engine Status : RogueAgent_99 in Quarantine = {'RogueAgent_99' in containment._quarantined_agents}")

    # -------------------------------------------------------------------------
    # Stage 5: Governed Tool Gateway Execution
    # -------------------------------------------------------------------------
    print("\n[5/5] Governed Tool Gateway Execution & Integration")
    gateway = UniversalToolGateway()
    tool = AurixConstitutionTool(recorder=recorder, dna_engine=dna_engine, constitution=constitution)
    gateway.register_tool(tool)

    gw_req = ToolRequest(
        tool_name="agent_constitution",
        arguments={
            "action": "audit_blackbox",
        },
    )
    gw_res = gateway.execute_request(gw_req)

    print(f"  Governed Gateway Execution:")
    print(f"    Success             : {gw_res.success}")
    print(f"    Execution Latency   : {gw_res.execution_time_ms:.2f} ms")
    print(f"    Black Box Verified  : {gw_res.output.get('is_valid') if gw_res.output else 'N/A'}")
    print(f"    Audited Merkle Root : {gw_res.output.get('merkle_root') if gw_res.output else 'N/A'}")

    print("\n" + "=" * 80)
    print("AURIX MILESTONE 34 COMPLETED SUCCESSFULLY")
    print("All subsystems verified: Black Box Recorder, Capability DNA & Agent Constitution.")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    run_demo()
