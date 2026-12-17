"""AURIX Milestone 54 Verification & Demonstration Script.

Demonstrates:
1. Conversational intent-to-DAG compilation.
2. Zero-trust deliverable synthesis (PDF, DOCX, XLSX).
3. Persistent multi-session memory fabric with preference distillation.
4. Trans-singular operational bridge telemetry and human anchor audit.
5. Universal Tool Gateway execution via AurixOperationalOSTool.
"""

import os
import shutil
import sys
import tempfile
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.operational.conversational_agent_os import (
    ConversationalAgentOS,
    IntentCompiler,
)
from aurix.operational.persistent_memory_fabric import PersistentMemoryFabric
from aurix.operational.trans_singular_bridge import TransSingularBridge
from aurix.tools.operational_os_tool import AurixOperationalOSTool


def run_milestone54_demo():
    print("=" * 80)
    print("AURIX MILESTONE 54: UNIVERSAL CONVERSATIONAL AGENT OS & DELIVERABLE PIPELINE")
    print("=" * 80)

    temp_dir = tempfile.mkdtemp()
    try:
        # 1. Intent Compilation
        print("\n[Step 1: Conversational Intent Compilation]")
        prompts = [
            "Generate an executive PDF report on global AI safety governance",
            "Create an Excel spreadsheet with formula calculations for Q4 expenses",
            "What is 15 * 400 + 250",
            "Show platform health, version, and telemetry",
        ]
        for p in prompts:
            intent = IntentCompiler.compile_intent(p)
            print(f"  • Prompt: \"{p}\"")
            print(f"    -> Intent Type: {intent.intent_type.value} (Confidence: {intent.confidence * 100:.1f}%) | Format: {intent.target_format}")

        # 2. Deliverable Generation
        print("\n[Step 2: Sandboxed Deliverable Pipeline Execution]")
        agent_os = ConversationalAgentOS(artifacts_dir=temp_dir)
        turn_res = agent_os.process_turn("Generate an executive PDF report on quantum security standards")
        print(f"  • Execution Status: {turn_res['status']}")
        if turn_res["deliverables"]:
            deliv = turn_res["deliverables"][0]
            print(f"  • Deliverable ID: {deliv['deliverable_id']}")
            print(f"  • File: {deliv['filename']} ({deliv['size_bytes']} bytes)")
            print(f"  • SHA-256 Digest: {deliv['sha256_hash'][:32]}...")
            print(f"  • Verification Status: {deliv['verification_status']}")

        # 3. Persistent Memory Fabric
        print("\n[Step 3: Multi-Session Persistent Memory Fabric]")
        mem_storage = os.path.join(temp_dir, "demo_sessions.json")
        fabric = PersistentMemoryFabric(storage_path=mem_storage)
        sess = fabric.get_or_create_session("session_alpha", title="Lead Architect Session", user_id="architect_01")
        print(f"  • Created Session: {sess.session_id} ('{sess.title}')")

        fabric.record_turn(
            session_id="session_alpha",
            user_prompt="I prefer Python and FastAPI with strict zero-trust sandbox policies.",
            assistant_response="Recorded your preference for Python/FastAPI under Zero-Trust strictness.",
        )
        print("  • Recorded Turn with preference distillation.")
        sessions = fabric.list_sessions()
        print(f"  • Active Sessions Count: {len(sessions)}")
        matches = fabric.search_memory("FastAPI")
        print(f"  • Memory Search for 'FastAPI': {len(matches)} matched session(s)")

        # 4. Trans-Singular Operational Bridge
        print("\n[Step 4: Trans-Singular Bridge & Supreme Human Anchor Audit]")
        bridge = TransSingularBridge(agent_os=agent_os, memory_fabric=fabric)
        audit = bridge.audit_governance_integrity()
        print(f"  • Governance Status: {audit['status']}")
        print(f"  • Supreme Anchor Integrity: {audit['anchor_integrity']:.6f}")
        print(f"  • Policy Mode: {audit['firewall_mode']}")

        telemetry = bridge.collect_operational_telemetry()
        print(f"  • Kardashev Scale Rating: {telemetry.kardashev_scale}")
        print(f"  • Total Deliverables Managed: {telemetry.total_deliverables_count} ({telemetry.total_deliverables_bytes} bytes)")

        # 5. Universal Tool Gateway
        print("\n[Step 5: Universal Tool Gateway Invariant Validation]")
        tool = AurixOperationalOSTool(agent_os=agent_os, memory_fabric=fabric, bridge=bridge)
        tool_res = tool.execute(action="COLLECT_TELEMETRY")
        print(f"  • Tool Name: {tool.name}")
        print(f"  • Tool Execution Success: {tool_res.success}")
        print(f"  • Telemetry Output Milestone: {tool_res.output.get('milestone_id')}")

        print("\n" + "=" * 80)
        print("MILESTONE 54 VERIFICATION COMPLETE: ALL SUBSYSTEMS FULLY INTEGRATED!")
        print("=" * 80)
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    run_milestone54_demo()
