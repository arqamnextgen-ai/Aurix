"""Unit tests for Milestone 28: Human Expertise Capture & Organization Brain.

Validates interactive demonstration recording, variable extraction, declarative
skill compilation, workflow replay, organizational knowledge graphs, semantic
search with RBAC, automated staleness detection, and Universal Tool Gateway execution.
"""

import time
import pytest
from typing import Dict, Any

from aurix.organization.expertise_capture import (
    ExpertiseCaptureRecorder,
    DemonstrationAnalyzer,
    SkillCompiler,
    SkillReplayEngine,
    ActionType,
    CapturedDemonstration,
    DemonstrationStep,
)
from aurix.organization.knowledge_graph import (
    OrganizationKnowledgeGraph,
    KnowledgeNode,
    KnowledgeEdge,
    NodeType,
    EdgeType,
    AccessLevel,
)
from aurix.organization.expiration_engine import (
    KnowledgeExpirationEngine,
    ExpirationPolicy,
    ReverificationRequest,
    StalenessStatus,
)
from aurix.organization.organization_brain import OrganizationBrain
from aurix.organization.department import Department, DepartmentType
from aurix.tools.expertise_tool import HumanExpertiseBrainTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest
from aurix.security.risk_tiers import RiskTier


class TestHumanExpertiseCapture:
    """Tests for human demonstration capture, parameter extraction, and skill replay."""

    def test_demonstration_recording_lifecycle(self):
        recorder = ExpertiseCaptureRecorder()
        demo = recorder.start_session(
            title="Fix Database Connection Pool Leak",
            goal="Identify leaked connections, patch pool recycling timeout, and verify tests pass.",
            author="SeniorSRE_Alice",
            domain="Infrastructure",
            demo_id="demo-db-leak-01",
        )
        assert demo.demo_id == "demo-db-leak-01"
        assert demo.status == "RECORDING"

        s1 = recorder.record_step(
            demo_id="demo-db-leak-01",
            action_type=ActionType.SHELL_COMMAND,
            target="grep -rn 'create_engine' /app/src/db.py",
            parameters={"project": "core-db", "file": "/app/src/db.py"},
            description="Locate DB engine instantiation",
            preconditions=["file_exists:/app/src/db.py"],
            postconditions=["match_found:create_engine"],
        )
        assert s1.step_id == "step-01"
        assert s1.action_type == ActionType.SHELL_COMMAND

        s2 = recorder.record_step(
            demo_id="demo-db-leak-01",
            action_type=ActionType.FILE_EDIT,
            target="/app/src/db.py",
            parameters={"project": "core-db", "pool_recycle": 1800},
            description="Set pool_recycle=1800 seconds",
            postconditions=["file_contains:pool_recycle=1800"],
        )
        assert s2.step_id == "step-02"

        s3 = recorder.record_step(
            demo_id="demo-db-leak-01",
            action_type=ActionType.VERIFICATION_STEP,
            target="pytest tests/test_db.py",
            parameters={"timeout": 60},
            description="Run database regression test suite",
            postconditions=["test_passed:true"],
        )
        assert s3.step_id == "step-03"

        finished = recorder.finish_session("demo-db-leak-01")
        assert finished.status == "CAPTURED"
        assert len(finished.steps) == 3

    def test_parameter_abstraction_and_invariants(self):
        recorder = ExpertiseCaptureRecorder()
        demo = recorder.start_session(
            title="Deploy Service Hotfix",
            goal="Deploy microservice container to staging",
            author="DevOps_Bob",
            demo_id="demo-deploy-02",
        )
        recorder.record_step(
            demo_id="demo-deploy-02",
            action_type=ActionType.SHELL_COMMAND,
            target="docker build -t aurix/payment-service:v2.1 /services/payment",
            parameters={"service": "payment-service", "version": "v2.1"},
            preconditions=["docker_daemon_active == True"],
            postconditions=["image_built == True"],
        )
        recorder.finish_session("demo-deploy-02")

        analyzer = DemonstrationAnalyzer()
        params = analyzer.extract_parameter_variables(demo)
        assert "service" in params
        assert params["service"]["default"] == "payment-service"
        assert "version" in params

        invariants = analyzer.infer_invariants(demo)
        assert "docker_daemon_active == True" in invariants["preconditions"]
        assert "image_built == True" in invariants["validation_criteria"]
        assert "RunTerminalCommandTool" in invariants["tool_dependencies"]

    def test_skill_compilation_into_executable_spec(self):
        recorder = ExpertiseCaptureRecorder()
        demo = recorder.start_session(
            title="Clean Cache & Restart Daemon",
            goal="Purge redis cache keys and restart daemon",
            author="SRE_Charlie",
            demo_id="demo-cache-03",
        )
        recorder.record_step(
            demo_id="demo-cache-03",
            action_type=ActionType.SHELL_COMMAND,
            target="redis-cli -p 6379 FLUSHDB",
            parameters={"port": 6379, "service": "redis"},
            description="Flush redis database",
        )
        recorder.record_step(
            demo_id="demo-cache-03",
            action_type=ActionType.SHELL_COMMAND,
            target="systemctl restart redis-server",
            parameters={"service": "redis"},
            description="Restart daemon process",
            postconditions=["exit_code == 0"],
        )
        recorder.finish_session("demo-cache-03")

        compiler = SkillCompiler()
        compiled = compiler.compile_skill(demo, skill_name="flush_and_restart_redis")
        assert compiled["name"] == "flush_and_restart_redis"
        assert len(compiled["workflow_dag"]) == 2
        assert compiled["workflow_dag"][0]["action_type"] == "SHELL_COMMAND"
        assert "FLUSHDB" in compiled["instructions"]

    def test_skill_replay_simulation(self):
        compiler = SkillCompiler()
        recorder = ExpertiseCaptureRecorder()
        demo = recorder.start_session(
            title="Verify File Integrity",
            goal="Verify config integrity",
            author="SecOps",
            demo_id="demo-integrity-04",
        )
        recorder.record_step(
            demo_id="demo-integrity-04",
            action_type=ActionType.FILE_EDIT,
            target="/etc/aurix/{{config_file}}",
            parameters={"config_file": "app.conf"},
            preconditions=["file_exists:app.conf"],
            postconditions=["integrity_verified:true"],
        )
        recorder.finish_session("demo-integrity-04")
        compiled = compiler.compile_skill(demo)

        replay_engine = SkillReplayEngine()

        # 1. Successful replay with simulated environment having the file
        res = replay_engine.replay_skill(
            compiled_skill=compiled,
            runtime_params={"config_file": "app.conf"},
            dry_run=True,
            simulated_env={"files": ["app.conf"]},
        )
        assert res["success"] is True
        assert res["executed_steps"] == 1
        assert res["trace"][0]["resolved_target"] == "/etc/aurix/app.conf"

        # 2. Precondition failure replay when file is missing
        fail_res = replay_engine.replay_skill(
            compiled_skill=compiled,
            runtime_params={"config_file": "app.conf"},
            dry_run=True,
            simulated_env={"files": ["other.conf"]},
        )
        assert fail_res["success"] is False
        assert fail_res["failed_step"] == "step-01"


class TestOrganizationKnowledgeGraph:
    """Tests for graph nodes, relational edges, semantic search, and RBAC."""

    def test_graph_nodes_edges_and_shortest_path(self):
        graph = OrganizationKnowledgeGraph()

        # Nodes
        n_eng = KnowledgeNode(
            node_id="dept-eng",
            node_type=NodeType.DEPARTMENT,
            title="Engineering Department",
            content="Core software engineering and systems division",
        )
        n_svc = KnowledgeNode(
            node_id="svc-auth",
            node_type=NodeType.SERVICE,
            title="Authentication Microservice",
            content="OAuth2 and mTLS authentication service",
            department_id="dept-eng",
        )
        n_sop = KnowledgeNode(
            node_id="sop-rotate-keys",
            node_type=NodeType.SOP,
            title="Auth Key Rotation SOP",
            content="Standard operating procedure for rotating RSA signing keys",
            department_id="dept-eng",
        )
        graph.add_node(n_eng)
        graph.add_node(n_svc)
        graph.add_node(n_sop)

        # Edges
        graph.add_edge("svc-auth", "dept-eng", EdgeType.OWNED_BY)
        graph.add_edge("sop-rotate-keys", "svc-auth", EdgeType.DEPENDS_ON)

        # Path: sop -> svc -> dept
        path = graph.find_path("sop-rotate-keys", "dept-eng")
        assert path == ["sop-rotate-keys", "svc-auth", "dept-eng"]

        # Blast radius of svc-auth: sop-rotate-keys depends on it
        blast = graph.get_blast_radius("svc-auth")
        assert blast["total_affected"] == 1
        assert blast["affected_nodes"][0]["node_id"] == "sop-rotate-keys"

    def test_semantic_query_with_rbac_security(self):
        graph = OrganizationKnowledgeGraph()

        # Public doc
        graph.add_node(KnowledgeNode(
            node_id="doc-handbook",
            node_type=NodeType.DOCUMENT,
            title="Employee Handbook",
            content="General company policies and holiday calendar",
            access_level=AccessLevel.PUBLIC,
            tags=["hr", "handbook"],
        ))

        # Internal doc
        graph.add_node(KnowledgeNode(
            node_id="doc-arch",
            node_type=NodeType.DOCUMENT,
            title="Kubernetes Architecture Guide",
            content="Container orchestration topology across 15 cloud regions",
            access_level=AccessLevel.INTERNAL,
            tags=["infrastructure", "kubernetes"],
        ))

        # Restricted doc (Finance department only)
        graph.add_node(KnowledgeNode(
            node_id="doc-fin-audit",
            node_type=NodeType.DOCUMENT,
            title="Q3 Cloud Compute Budget",
            content="Confidential financial spend analysis on GPU nodes",
            department_id="dept-finance",
            access_level=AccessLevel.RESTRICTED,
            tags=["finance", "cloud", "gpu"],
        ))

        # Confidential doc (Executive Brain only)
        graph.add_node(KnowledgeNode(
            node_id="doc-merger",
            node_type=NodeType.DOCUMENT,
            title="Strategic Acquisition Roadmap",
            content="Highly confidential M&A roadmap for autonomous robotics startups",
            access_level=AccessLevel.CONFIDENTIAL,
            tags=["merger", "roadmap"],
        ))

        # 1. Public user query
        hits_public = graph.query_semantic("handbook holiday", department_id="dept-eng", user_role="JUNIOR_DEV")
        assert len(hits_public) >= 1
        assert hits_public[0]["node"]["node_id"] == "doc-handbook"

        # 2. Engineering user searching for budget: restricted to finance
        hits_eng = graph.query_semantic("budget gpu", department_id="dept-eng", user_role="JUNIOR_DEV")
        assert not any(h["node"]["node_id"] == "doc-fin-audit" for h in hits_eng)

        # 3. Finance user searching for budget: allowed!
        hits_fin = graph.query_semantic("budget gpu", department_id="dept-finance", user_role="ANALYST")
        assert any(h["node"]["node_id"] == "doc-fin-audit" for h in hits_fin)

        # 4. Confidential document: blocked for non-executive
        hits_regular = graph.query_semantic("acquisition roadmap", department_id="dept-eng", user_role="TECH_LEAD")
        assert not any(h["node"]["node_id"] == "doc-merger" for h in hits_regular)

        # 5. Confidential document: visible to VP_HEAD
        hits_vp = graph.query_semantic("acquisition roadmap", department_id="dept-eng", user_role="VP_HEAD")
        assert any(h["node"]["node_id"] == "doc-merger" for h in hits_vp)


class TestKnowledgeExpirationEngine:
    """Tests for TTL decay, event-driven invalidation cascade, and re-verification."""

    def test_temporal_staleness_decay(self):
        graph = OrganizationKnowledgeGraph()
        t0 = 100000.0

        # Node with 1000 seconds TTL
        node = KnowledgeNode(
            node_id="sop-deploy",
            node_type=NodeType.SOP,
            title="Production Deployment SOP",
            content="Step by step deployment checklist",
            ttl_seconds=1000.0,
            last_verified_at=t0,
            updated_at=t0,
        )
        graph.add_node(node)

        engine = KnowledgeExpirationEngine(graph=graph)

        # At t0: completely fresh
        eval_t0 = engine.evaluate_node_staleness("sop-deploy", current_time=t0)
        assert eval_t0["status"] == StalenessStatus.FRESH.value
        assert eval_t0["staleness_score"] == 0.0

        # At t0 + 400s (40% of TTL): aging
        eval_t400 = engine.evaluate_node_staleness("sop-deploy", current_time=t0 + 400.0)
        assert eval_t400["status"] == StalenessStatus.AGING.value
        assert eval_t400["staleness_score"] == 0.4

        # At t0 + 800s (80% of TTL): stale!
        eval_t800 = engine.evaluate_node_staleness("sop-deploy", current_time=t0 + 800.0)
        assert eval_t800["status"] == StalenessStatus.STALE.value
        assert eval_t800["is_stale"] is True

        # At t0 + 1200s (>100% of TTL): expired!
        eval_t1200 = engine.evaluate_node_staleness("sop-deploy", current_time=t0 + 1200.0)
        assert eval_t1200["status"] == StalenessStatus.EXPIRED.value

    def test_event_driven_invalidation_cascade(self):
        graph = OrganizationKnowledgeGraph()
        t0 = 100000.0

        # Codebase and dependent SOP
        code_node = KnowledgeNode(
            node_id="repo-gateway",
            node_type=NodeType.CODEBASE,
            title="API Gateway Repository",
            content="Golang API Gateway codebase",
            last_verified_at=t0,
            updated_at=t0,
        )
        sop_node = KnowledgeNode(
            node_id="sop-gateway-config",
            node_type=NodeType.SOP,
            title="Gateway Config Guide",
            content="Documentation for routing rules and rate limits",
            department_id="dept-sre",
            last_verified_at=t0,
            updated_at=t0,
        )
        graph.add_node(code_node)
        graph.add_node(sop_node)

        # SOP depends on repo-gateway
        graph.add_edge("sop-gateway-config", "repo-gateway", EdgeType.DEPENDS_ON)

        engine = KnowledgeExpirationEngine(graph=graph)

        # Simulating Git Commit event modifying repo-gateway
        invalidated = engine.handle_event_invalidation(
            event_type="GIT_COMMIT",
            affected_entity_id="repo-gateway",
            reason="Route handler refactor broke legacy endpoint",
        )
        assert "sop-gateway-config" in invalidated
        assert sop_node.is_stale is True

        # Check that re-verification request was scheduled
        assert len(engine.reverification_queue) >= 1
        req = list(engine.reverification_queue.values())[0]
        assert req.node_id == "sop-gateway-config"
        assert req.priority == "CRITICAL"

        # Verify and refresh SOP
        engine.verify_and_refresh_node(
            node_id="sop-gateway-config",
            verifier_id="LeadSRE_Dan",
            new_content="Updated documentation reflecting new route handlers",
            verification_timestamp=t0 + 5000.0,
        )
        assert sop_node.is_stale is False
        assert sop_node.staleness_score == 0.0
        assert req.status == "VERIFIED"


class TestUnifiedOrganizationBrainAndTool:
    """Tests for OrganizationBrain orchestration and HumanExpertiseBrainTool execution."""

    def test_organization_brain_full_workflow(self):
        brain = OrganizationBrain(org_name="AURIX Autonomous Enterprise")

        # 1. Register department
        dept = Department(department_id="dept-core", name="Core Systems", dept_type=DepartmentType.ENGINEERING)
        brain.register_department(dept)

        # 2. Index documentation
        doc = brain.index_knowledge(
            title="Kernel Concurrency Protocol",
            content="Mutex locking and lock-free thread queues",
            node_type=NodeType.DOCUMENT,
            department_id="dept-core",
            tags=["concurrency", "kernel"],
        )
        assert doc.node_id in brain.knowledge_graph.nodes

        # 3. Capture demonstration and compile skill
        demo = brain.start_expertise_capture(
            title="Profile Concurrency Lock Contention",
            goal="Capture lock contention profile using perf",
            author="Architect_Zack",
        )
        brain.record_demonstration_step(
            demo_id=demo.demo_id,
            action_type=ActionType.SHELL_COMMAND,
            target="perf lock record -- ./bin/aurix_kernel",
            parameters={"binary": "aurix_kernel"},
            description="Record kernel locks",
        )
        compiled = brain.compile_demonstration_to_skill(demo_id=demo.demo_id)
        assert compiled["name"] == "profile_concurrency_lock_contention"

        # 4. Search indexed knowledge
        query_hits = brain.query_knowledge("concurrency lock queues", user_role="VP_HEAD")
        assert len(query_hits) >= 1
        assert query_hits[0]["node"]["title"] == "Kernel Concurrency Protocol"

    def test_tool_gateway_expertise_brain_execution(self):
        tool = HumanExpertiseBrainTool()
        gateway = UniversalToolGateway()
        gateway.register_tool(tool)

        # 1. Start Capture
        req_start = ToolRequest(
            tool_name="expertise_brain",
            arguments={"action": "START_CAPTURE", "title": "Rollback Bad Pod Deployment", "goal": "Revert k8s deployment to prior revision"},
            caller_agent_id="SRE_Agent",
        )
        res_start = gateway.execute_request(req_start)
        assert res_start.success is True
        did = res_start.output["demo_id"]

        # 2. Record Step
        req_step = ToolRequest(
            tool_name="expertise_brain",
            arguments={
                "action": "RECORD_STEP",
                "demo_id": did,
                "action_type": "SHELL_COMMAND",
                "target": "kubectl rollout undo deployment/api-server",
                "parameters": {"deployment": "api-server"},
                "description": "Undo bad rollout",
                "postconditions": ["rollout_status == SUCCESS"],
            },
            caller_agent_id="SRE_Agent",
        )
        res_step = gateway.execute_request(req_step)
        assert res_step.success is True

        # 3. Compile Skill
        req_comp = ToolRequest(
            tool_name="expertise_brain",
            arguments={"action": "COMPILE_SKILL", "demo_id": did, "skill_name": "rollback_bad_pod"},
            caller_agent_id="SRE_Agent",
        )
        res_comp = gateway.execute_request(req_comp)
        assert res_comp.success is True
        assert res_comp.output["name"] == "rollback_bad_pod"

        # 4. Index Knowledge via Gateway
        req_index = ToolRequest(
            tool_name="expertise_brain",
            arguments={
                "action": "INDEX_KNOWLEDGE",
                "title": "Incident Recovery Playbook",
                "content": "Emergency playbook for cluster node partitions and recovery",
                "node_type": "SOP",
                "tags": ["incident", "playbook", "recovery"],
            },
            caller_agent_id="SRE_Agent",
        )
        res_index = gateway.execute_request(req_index)
        assert res_index.success is True
        nid = res_index.output["node_id"]

        # 5. Query Knowledge via Gateway
        req_query = ToolRequest(
            tool_name="expertise_brain",
            arguments={"action": "QUERY_KNOWLEDGE", "query_text": "incident cluster recovery playbook"},
            caller_agent_id="SRE_Agent",
        )
        res_query = gateway.execute_request(req_query)
        assert res_query.success is True
        assert res_query.output["results_count"] >= 1
