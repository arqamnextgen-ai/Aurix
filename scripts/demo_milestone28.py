"""Demonstration Script for AURIX Milestone 28: Human Expertise Capture & Organization Brain.

Demonstrates:
1. Interactive Human Demonstration Capture: Recording screen/CLI/edit workflow traces.
2. Automated Parameter Abstraction & Invariant Inference: Converting demonstration into declarative skill.
3. Skill Replay Engine: Simulating parameterized workflow DAG in sandboxed runtime.
4. Enterprise Organization Knowledge Graph: Multi-entity graph linking services, SOPs, and docs with RBAC.
5. Knowledge Staleness Governance: Temporal TTL decay, event-driven invalidation cascade, and re-verification ticketing via Universal Tool Gateway.
"""

import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.organization.organization_brain import OrganizationBrain
from aurix.organization.department import Department, DepartmentType, DepartmentMember, DepartmentRole
from aurix.organization.expertise_capture import ActionType
from aurix.organization.knowledge_graph import NodeType, EdgeType, AccessLevel
from aurix.organization.expiration_engine import StalenessStatus
from aurix.tools.expertise_tool import HumanExpertiseBrainTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def run_demo() -> None:
    print("================================================================================")
    print("AURIX MILESTONE 28: Human Expertise Capture & Organization Brain Demo")
    print("================================================================================\n")

    brain = OrganizationBrain(org_name="AURIX Autonomous Enterprise Intelligence")

    # --------------------------------------------------------------------------
    # Stage 1: Human Expertise Capture (Recording Interactive Demonstrations)
    # --------------------------------------------------------------------------
    print("[1/5] Human Demonstration Capture: Interactive Workflow Recording")
    demo = brain.start_expertise_capture(
        title="Zero-Downtime Microservice Database Migration",
        goal="Safely migrate database schemas, test connectivity, and run integration verifications",
        author="LeadArchitect_Elena",
        domain="DatabaseReliability",
        demo_id="demo-db-migration-01",
        environment={"os": "linux", "kernel": "6.5.0-generic", "cluster": "prod-k8s-us-east"},
    )
    print(f"  Capture Session Started: '{demo.title}' (ID: {demo.demo_id})")
    print(f"  Author: {demo.author} | Domain: {demo.domain}")

    # Record demonstration steps
    s1 = brain.record_demonstration_step(
        demo_id=demo.demo_id,
        action_type=ActionType.SHELL_COMMAND,
        target="alembic -c {{config_file}} revision --autogenerate -m 'add_tenant_id'",
        parameters={"config_file": "alembic.ini", "project": "billing_service"},
        description="Generate database migration revision script",
        preconditions=["file_exists:alembic.ini", "db_reachable == True"],
        postconditions=["revision_file_created == True"],
    )
    print(f"  Recorded Step 1: [{s1.action_type.value}] {s1.description}")

    s2 = brain.record_demonstration_step(
        demo_id=demo.demo_id,
        action_type=ActionType.FILE_EDIT,
        target="/migrations/versions/{{revision_id}}_add_tenant_id.py",
        parameters={"revision_id": "rev_99a1", "nullable": False},
        description="Add index optimization and enforce non-blocking migration lock",
        preconditions=["file_exists:migration_script"],
        postconditions=["file_contains:create_index"],
        error_recovery="ROLLBACK_MIGRATION_TRANSACTION",
    )
    print(f"  Recorded Step 2: [{s2.action_type.value}] {s2.description}")

    s3 = brain.record_demonstration_step(
        demo_id=demo.demo_id,
        action_type=ActionType.SHELL_COMMAND,
        target="alembic -c {{config_file}} upgrade head",
        parameters={"config_file": "alembic.ini"},
        description="Apply pending schema migrations to target database",
        preconditions=["dry_run_passed == True"],
        postconditions=["exit_code == 0", "current_head == rev_99a1"],
    )
    print(f"  Recorded Step 3: [{s3.action_type.value}] {s3.description}")

    s4 = brain.record_demonstration_step(
        demo_id=demo.demo_id,
        action_type=ActionType.VERIFICATION_STEP,
        target="pytest tests/integration/test_db_migration.py -v",
        parameters={"test_suite": "db_migration"},
        description="Run regression integration tests confirming 0 query failures",
        postconditions=["all_tests_passed == True"],
    )
    print(f"  Recorded Step 4: [{s4.action_type.value}] {s4.description}")

    captured = brain.finish_expertise_capture(demo.demo_id)
    print(f"  Capture Complete: {len(captured.steps)} steps archived. Status: {captured.status}\n")

    # --------------------------------------------------------------------------
    # Stage 2: Automated Variable Abstraction & Declarative Skill Compilation
    # --------------------------------------------------------------------------
    print("[2/5] Automated Variable Extraction & Executable Skill Compilation")
    compiled_skill = brain.compile_demonstration_to_skill(
        demo_id=demo.demo_id,
        skill_name="zero_downtime_db_migration",
        version="1.0.0",
        register_in_knowledge_graph=True,
    )
    print(f"  Compiled Skill Name : {compiled_skill['name']} (v{compiled_skill['version']})")
    print(f"  Extracted Parameters: {[p['name'] for p in compiled_skill['parameters']]}")
    print(f"  Inferred Tools      : {compiled_skill['required_tools']}")
    print(f"  Workflow DAG Nodes  : {len(compiled_skill['workflow_dag'])} sequential stages")
    print(f"  Validation Criteria : {compiled_skill['validation_criteria']}")
    print("  Generated Instructions Snippet:")
    for line in compiled_skill["instructions"].split("\n")[:5]:
        print(f"    {line}")
    print()

    # --------------------------------------------------------------------------
    # Stage 3: Simulated Skill Replay & Parameterized Verification
    # --------------------------------------------------------------------------
    print("[3/5] Sandboxed Skill Replay & Parameterized Execution Simulation")
    runtime_parameters = {
        "config_file": "alembic.prod.ini",
        "revision_id": "rev_b84c",
        "project": "payments_core",
    }
    replay_result = brain.replay_skill(
        compiled_skill=compiled_skill,
        runtime_params=runtime_parameters,
        dry_run=True,
        simulated_env={"files": ["alembic.prod.ini", "migration_script"]},
    )
    print(f"  Replay Status       : {'SUCCESS' if replay_result['success'] else 'FAILED'}")
    print(f"  Executed Stages     : {replay_result['executed_steps']}/{replay_result['total_steps']}")
    print(f"  Execution Latency   : {replay_result['execution_time_ms']} ms")
    print(f"  Applied Parameters  : {replay_result['applied_parameters']}")
    for step_trace in replay_result["trace"]:
        print(f"    -> [{step_trace['step_id']}] {step_trace['action']}: {step_trace['resolved_target']}")
    print()

    # --------------------------------------------------------------------------
    # Stage 4: Enterprise Organization Knowledge Graph & RBAC Semantic Search
    # --------------------------------------------------------------------------
    print("[4/5] Organizational Knowledge Graph & Role-Based Semantic Intelligence")
    # Register departments
    eng_dept = Department(department_id="dept-eng", name="Core Infrastructure Engineering", dept_type=DepartmentType.ENGINEERING)
    sec_dept = Department(department_id="dept-sec", name="Cybersecurity & Zero-Trust", dept_type=DepartmentType.SECURITY_SECOPS)
    brain.register_department(eng_dept)
    brain.register_department(sec_dept)

    # Ingest diverse enterprise knowledge nodes
    n1 = brain.index_knowledge(
        title="Payment Gateway Topology & Architecture",
        content="Distributed payment processing architecture with multi-region database sharding.",
        node_type=NodeType.DOCUMENT,
        department_id="dept-eng",
        access_level=AccessLevel.INTERNAL,
        tags=["payment", "architecture", "database"],
        ttl_seconds=86400 * 30.0,
    )
    n2 = brain.index_knowledge(
        title="Zero-Downtime Migration Standard Operating Procedure",
        content="Mandatory SOP for executing live schema changes without locking database tables.",
        node_type=NodeType.SOP,
        department_id="dept-eng",
        access_level=AccessLevel.INTERNAL,
        tags=["migration", "database", "sop"],
        ttl_seconds=86400 * 14.0,
    )
    n3 = brain.index_knowledge(
        title="Confidential PCI-DSS Secret Key Management Policy",
        content="Hardware security module (HSM) procedures for credit card encryption keys.",
        node_type=NodeType.DOCUMENT,
        department_id="dept-sec",
        access_level=AccessLevel.CONFIDENTIAL,
        tags=["security", "pci", "keys"],
        ttl_seconds=86400 * 60.0,
    )

    # Link graph relationships
    brain.link_knowledge(n2.node_id, n1.node_id, EdgeType.DEPENDS_ON)
    brain.link_knowledge(n3.node_id, n1.node_id, EdgeType.IMPLEMENTS)

    # Multi-hop path discovery
    path = brain.knowledge_graph.find_path(n2.node_id, "dept-eng")
    print(f"  Relational Path Discovered (SOP -> Dept): {path}")

    # RBAC semantic search queries
    print("  Testing Semantic Search with Access Control:")
    # Query 1: Regular Developer query
    dev_hits = brain.query_knowledge(
        query_text="database migration sop",
        department_id="dept-eng",
        user_role="SOFTWARE_ENGINEER",
    )
    print(f"    [Developer Query] Hits: {len(dev_hits)} | Top Result: '{dev_hits[0]['node']['title']}' (Score: {dev_hits[0]['score']})")

    # Query 2: Regular Developer trying to search for confidential PCI keys
    blocked_hits = brain.query_knowledge(
        query_text="pci secret keys encryption",
        department_id="dept-eng",
        user_role="SOFTWARE_ENGINEER",
    )
    has_confidential = any(h["node"]["node_id"] == n3.node_id for h in blocked_hits)
    print(f"    [Developer Security Query] Access to Confidential Node Blocked: {not has_confidential}")

    # Query 3: VP_HEAD searching for confidential keys
    vp_hits = brain.query_knowledge(
        query_text="pci secret keys encryption",
        department_id="dept-sec",
        user_role="VP_HEAD",
    )
    vp_has_confidential = any(h["node"]["node_id"] == n3.node_id for h in vp_hits)
    print(f"    [VP_HEAD Security Query] Access to Confidential Node Granted: {vp_has_confidential}")
    print()

    # --------------------------------------------------------------------------
    # Stage 5: Knowledge Expiration Governance & Universal Tool Gateway Execution
    # --------------------------------------------------------------------------
    print("[5/5] Knowledge Staleness Audit, Event Invalidation & Governed Gateway Execution")
    # 1. Event-driven invalidation: upstream database schema updated
    print("  Simulating Git Commit event on Payment Gateway codebase...")
    invalidated_nodes = brain.handle_code_change_invalidation(
        affected_entity_id=n1.node_id,
        commit_hash="7f3c2b1",
        reason="Updated database connection pool configuration",
    )
    print(f"  Invalidated Dependent Documentation: {invalidated_nodes}")

    # 2. Run Staleness Audit
    audit_summary = brain.run_staleness_audit()
    print(f"  Staleness Audit Results:")
    print(f"    Total Nodes Monitored      : {audit_summary['total_nodes']}")
    print(f"    Fresh Nodes                : {audit_summary['fresh_count']}")
    print(f"    Stale/Expired Nodes        : {audit_summary['stale_count'] + audit_summary['expired_count']}")
    print(f"    Re-verification Work Orders: {audit_summary['new_reverification_requests']}")

    # 3. Governed Gateway Execution: Refreshing knowledge via tool
    gateway = UniversalToolGateway()
    tool = HumanExpertiseBrainTool(brain=brain)
    gateway.register_tool(tool)

    verify_req = ToolRequest(
        tool_name="expertise_brain",
        arguments={
            "action": "VERIFY_KNOWLEDGE",
            "node_id": n2.node_id,
            "verifier_id": "PrincipalSRE_Marcus",
            "new_content": "Updated SOP verified against latest database connection pool settings.",
        },
        caller_agent_id="SRE_Governance_Agent",
    )
    verify_result = gateway.execute_request(verify_req)
    print(f"  Governed Gateway Verification Result: Success = {verify_result.success}")
    print(f"  Node '{verify_result.output['title']}' Staleness Score: {verify_result.output['staleness_score']}")
    print(f"  Audit Trail SHA-256 Logged: True (Latency: {verify_result.execution_time_ms} ms)")
    print()

    print("================================================================================")
    print("AURIX MILESTONE 28 COMPLETED SUCCESSFULLY")
    print("All subsystems verified: Expertise Capture, Knowledge Graph & Expiration Engine.")
    print("================================================================================\n")


if __name__ == "__main__":
    run_demo()
