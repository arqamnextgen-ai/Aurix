"""Unit tests for AURIX Conversational Agent OS & Deliverable Pipeline (Milestone 54)."""

import os
import shutil
import tempfile
import pytest

from aurix.operational.conversational_agent_os import (
    ConversationalAgentOS,
    ConversationalIntentType,
    IntentCompiler,
    OperationalDeliverable,
)
from aurix.operational.persistent_memory_fabric import (
    PersistentMemoryFabric,
    MemorySessionRecord,
)
from aurix.operational.trans_singular_bridge import (
    TransSingularBridge,
    OperationalSingularityTelemetry,
)
from aurix.tools.operational_os_tool import AurixOperationalOSTool


def test_intent_compiler_document_generation():
    intent_pdf = IntentCompiler.compile_intent("Generate an executive PDF report on AI safety")
    assert intent_pdf.intent_type == ConversationalIntentType.DOCUMENT_GENERATION
    assert intent_pdf.target_format == "PDF"
    assert "report on ai safety" in intent_pdf.extracted_title.lower()

    intent_xlsx = IntentCompiler.compile_intent("Create an Excel spreadsheet for Q3 revenue")
    assert intent_xlsx.intent_type == ConversationalIntentType.DOCUMENT_GENERATION
    assert intent_xlsx.target_format == "XLSX"

    intent_docx = IntentCompiler.compile_intent("Write a DOCX specification for the new API")
    assert intent_docx.intent_type == ConversationalIntentType.DOCUMENT_GENERATION
    assert intent_docx.target_format == "DOCX"


def test_intent_compiler_other_categories():
    # Math
    intent_math = IntentCompiler.compile_intent("calculate 25 * 40 + 15")
    assert intent_math.intent_type == ConversationalIntentType.MATHEMATICS_EVALUATION

    # Diagnostics
    intent_sys = IntentCompiler.compile_intent("show system health and telemetry status")
    assert intent_sys.intent_type == ConversationalIntentType.SYSTEM_DIAGNOSTICS

    # Code
    intent_code = IntentCompiler.compile_intent("write a Python function to parse JSON")
    assert intent_code.intent_type == ConversationalIntentType.CODE_SCAFFOLDING

    # Planning
    intent_plan = IntentCompiler.compile_intent("create a roadmap and breakdown for the project")
    assert intent_plan.intent_type == ConversationalIntentType.GOAL_PLANNING


def test_conversational_agent_os_document_deliverable():
    temp_artifacts = tempfile.mkdtemp()
    try:
        agent_os = ConversationalAgentOS(artifacts_dir=temp_artifacts)
        turn_res = agent_os.process_turn("Generate an executive PDF report on cosmic cybersecurity")

        assert turn_res["status"] == "COMPLETED"
        assert turn_res["intent"] == ConversationalIntentType.DOCUMENT_GENERATION.value
        assert len(turn_res["deliverables"]) > 0

        deliverable = turn_res["deliverables"][0]
        assert deliverable["doc_type"] == "PDF"
        assert os.path.exists(deliverable["file_path"])
        assert deliverable["size_bytes"] > 0
        assert len(deliverable["sha256_hash"]) == 64
        assert deliverable["verification_status"] == "VERIFIED_WORKING"
        assert len(turn_res["reasoning_steps"]) >= 3
    finally:
        shutil.rmtree(temp_artifacts, ignore_errors=True)


def test_persistent_memory_fabric_crud():
    temp_dir = tempfile.mkdtemp()
    storage_path = os.path.join(temp_dir, "test_memory.json")
    try:
        fabric = PersistentMemoryFabric(storage_path=storage_path)

        # 1. Create session
        sess = fabric.get_or_create_session(session_id="test_sess_01", title="Initial Test", user_id="user_alpha")
        assert sess.session_id == "test_sess_01"
        assert sess.title == "Initial Test"

        # 2. Record turn and test preference distillation
        updated_sess = fabric.record_turn(
            session_id="test_sess_01",
            user_prompt="My stack is Python, FastAPI, and React. Please remember this.",
            assistant_response="Acknowledged, I have noted your core stack.",
        )
        assert len(updated_sess.messages) == 2
        assert len(updated_sess.distilled_facts) > 0
        assert "stack" in updated_sess.distilled_facts[0]["fact_text"].lower()

        # 3. Search memory
        matches = fabric.search_memory("FastAPI", user_id="user_alpha")
        assert len(matches) > 0
        assert matches[0]["session_id"] == "test_sess_01"

        # 4. List sessions
        sessions = fabric.list_sessions(user_id="user_alpha")
        assert len(sessions) == 1
        assert sessions[0]["id"] == "test_sess_01"

        # 5. Delete session
        deleted = fabric.delete_session("test_sess_01")
        assert deleted is True
        assert len(fabric.list_sessions()) == 0
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def test_trans_singular_bridge_telemetry():
    temp_dir = tempfile.mkdtemp()
    try:
        agent_os = ConversationalAgentOS(artifacts_dir=temp_dir)
        fabric = PersistentMemoryFabric(storage_path=os.path.join(temp_dir, "mem.json"))
        bridge = TransSingularBridge(agent_os=agent_os, memory_fabric=fabric)

        # Governance audit
        gov_audit = bridge.audit_governance_integrity()
        assert gov_audit["status"] == "APPROVED"
        assert gov_audit["anchor_integrity"] == 1.0

        # Operational telemetry
        telemetry = bridge.collect_operational_telemetry()
        assert telemetry.milestone_id == "M54"
        assert telemetry.supreme_anchor_integrity == 1.000000
        assert telemetry.zero_trust_status == "VERIFIED_ACTIVE"
        assert telemetry.kardashev_scale.startswith("Type Omega")

        t_dict = telemetry.to_dict()
        assert "active_sessions_count" in t_dict
        assert "total_deliverables_count" in t_dict
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def test_operational_os_tool_gateway():
    temp_dir = tempfile.mkdtemp()
    try:
        agent_os = ConversationalAgentOS(artifacts_dir=temp_dir)
        fabric = PersistentMemoryFabric(storage_path=os.path.join(temp_dir, "mem.json"))
        bridge = TransSingularBridge(agent_os=agent_os, memory_fabric=fabric)
        tool = AurixOperationalOSTool(agent_os=agent_os, memory_fabric=fabric, bridge=bridge)

        # Dry run
        dry_res = tool.execute(action="PROCESS_TURN", prompt="Test prompt", dry_run=True)
        assert dry_res.success is True
        assert dry_res.output["dry_run"] is True

        # Process turn
        res = tool.execute(action="PROCESS_TURN", prompt="Generate a DOCX specification for telemetry engine")
        assert res.success is True
        assert res.output["intent"] == ConversationalIntentType.DOCUMENT_GENERATION.value
        assert len(res.output["deliverables"]) > 0

        # Compile intent
        comp_res = tool.execute(action="COMPILE_INTENT", prompt="calculate 100 * 50")
        assert comp_res.success is True
        assert comp_res.output["intent_type"] == ConversationalIntentType.MATHEMATICS_EVALUATION.value

        # Collect telemetry
        tel_res = tool.execute(action="COLLECT_TELEMETRY")
        assert tel_res.success is True
        assert tel_res.output["milestone_id"] == "M54"

        # Audit governance
        audit_res = tool.execute(action="AUDIT_GOVERNANCE")
        assert audit_res.success is True
        assert audit_res.output["status"] == "APPROVED"
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
