"""Unit tests for Milestone 29: Autonomous Experiment Designer & Synthetic Environments.

Validates schema-driven synthetic dataset generation, in-memory mock databases and snapshots,
stateful mock REST/RPC endpoints, chaos fault injection, autonomous hypothesis formulation,
controlled experiment loops with Welch's t-test statistical significance, and skill
evolution graphs with dependency drift detection and generational promotion.
"""

import math
import pytest
from typing import Dict, Any

from aurix.synthetic.environment_builder import (
    SyntheticEnvironmentBuilder,
    SyntheticEnvironment,
    MockDatabase,
    SyntheticDataGenerator,
    EnvironmentStatus,
)
from aurix.synthetic.experiment_designer import (
    AutonomousExperimentDesigner,
    ExperimentalHypothesis,
    ExperimentTreatment,
    HypothesisStatus,
    MetricObjective,
)
from aurix.synthetic.evolution_graph import (
    SkillEvolutionGraph,
    CapabilityDependency,
    EvolutionStatus,
    DependencyType,
)
from aurix.tools.experiment_tool import AutonomousExperimentTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


class TestSyntheticEnvironmentBuilder:
    """Tests for synthetic environment provisioning, mock endpoints, and in-memory databases."""

    def test_synthetic_data_generator_schemas_and_edge_cases(self):
        generator = SyntheticDataGenerator(seed=123)
        schema = {
            "user_id": "integer",
            "full_name": "name",
            "email_addr": "email",
            "balance": "float",
            "is_verified": "boolean",
            "status": "status",
        }
        # Generate 15 records including edge cases
        records = generator.generate_records(schema=schema, count=15, include_edge_cases=True)
        assert len(records) == 15

        # Check edge case on index 0
        edge_row = records[0]
        assert edge_row["user_id"] == 1
        assert edge_row["balance"] == -0.01
        assert edge_row["is_verified"] is False
        assert "edge.user" in edge_row["email_addr"]

        # Check normal row on index 1
        norm_row = records[1]
        assert norm_row["balance"] > 0
        assert "@" in norm_row["email_addr"]

    def test_mock_database_operations_and_snapshots(self):
        db = MockDatabase(db_name="test_billing")
        db.create_table("accounts", {"id": "integer", "owner": "string", "balance": "float"})

        db.insert("accounts", {"id": 1, "owner": "Acme Corp", "balance": 1500.0})
        db.insert("accounts", {"id": 2, "owner": "Beta Inc", "balance": 500.0})
        assert db.count("accounts") == 2

        # Filtered select
        rich_accounts = db.select("accounts", filter_fn=lambda r: r["balance"] > 1000.0)
        assert len(rich_accounts) == 1
        assert rich_accounts[0]["owner"] == "Acme Corp"

        # Create snapshot and mutate
        db.create_snapshot("snap_v1")
        db.insert("accounts", {"id": 3, "owner": "Gamma LLC", "balance": 99.0})
        assert db.count("accounts") == 3

        # Rollback snapshot
        ok = db.rollback_snapshot("snap_v1")
        assert ok is True
        assert db.count("accounts") == 2
        assert not any(r["owner"] == "Gamma LLC" for r in db.select("accounts"))

    def test_synthetic_environment_endpoints_and_chaos_faults(self):
        builder = SyntheticEnvironmentBuilder()
        env = builder.provision_environment(name="checkout_sandbox", env_id="env-chk-01")
        assert env.status == EnvironmentStatus.ACTIVE

        # Add mock REST endpoint
        ep = env.add_mock_endpoint(
            path="/api/v1/charge",
            method="POST",
            status_code=200,
            response_payload={"transaction_id": "tx_9982", "status": "APPROVED"},
            latency_ms=10.0,
        )
        assert ep.endpoint_id == "POST:/api/v1/charge"

        # Normal request
        resp = env.simulate_request(
            path="/api/v1/charge",
            method="POST",
            payload={"amount": 49.99, "currency": "USD"},
        )
        assert resp["success"] is True
        assert resp["status_code"] == 200
        assert resp["payload"]["transaction_id"] == "tx_9982"
        assert ep.call_count == 1

        # 404 on missing endpoint
        resp_404 = env.simulate_request(path="/api/v1/unknown", method="GET")
        assert resp_404["status_code"] == 404

        # Inject Chaos Fault
        env.inject_chaos_fault(
            target_endpoint="POST:/api/v1/charge",
            fault_type="SERVICE_UNAVAILABLE",
        )
        assert env.status == EnvironmentStatus.DEGRADED

        # Request during fault
        resp_fault = env.simulate_request(path="/api/v1/charge", method="POST")
        assert resp_fault["status_code"] == 503
        assert resp_fault["success"] is False

        # Reset environment
        env.reset()
        assert env.status == EnvironmentStatus.ACTIVE
        assert len(env.active_faults) == 0

        # Teardown
        builder.teardown_all()
        assert len(builder.environments) == 0


class TestAutonomousExperimentDesigner:
    """Tests for hypothesis formulation, randomized trials, and statistical significance."""

    def test_hypothesis_formulation_and_design(self):
        designer = AutonomousExperimentDesigner()
        hypo = designer.formulate_hypothesis(
            statement="Increasing redis connection pool from 5 to 25 reduces P95 query latency by > 20%",
            target_metric="latency_ms",
            objective=MetricObjective.MINIMIZE_LATENCY,
            baseline_threshold=120.0,
            expected_delta_percent=20.0,
            hypothesis_id="hypo-pool-01",
        )
        assert hypo.hypothesis_id == "hypo-pool-01"
        assert hypo.status == HypothesisStatus.FORMULATED

        treatments = [
            ExperimentTreatment(treatment_id="t-control", name="Control (Pool=5)", parameters={"pool_size": 5}, is_control=True),
            ExperimentTreatment(treatment_id="t-v1", name="Variant A (Pool=15)", parameters={"pool_size": 15}),
            ExperimentTreatment(treatment_id="t-v2", name="Variant B (Pool=25)", parameters={"pool_size": 25}),
        ]
        exp = designer.design_experiment(
            hypothesis_id="hypo-pool-01",
            treatments=treatments,
            sample_size_per_variant=25,
            experiment_id="exp-pool-test",
        )
        assert exp["experiment_id"] == "exp-pool-test"
        assert len(exp["treatments"]) == 3

    def test_controlled_experiment_loop_and_significance(self):
        designer = AutonomousExperimentDesigner()
        hypo = designer.formulate_hypothesis(
            statement="Applying SIMD vectorization reduces tensor math latency by > 30%",
            target_metric="latency_ms",
            objective=MetricObjective.MINIMIZE_LATENCY,
            baseline_threshold=100.0,
            expected_delta_percent=30.0,
        )
        treatments = [
            ExperimentTreatment(treatment_id="ctrl", name="Scalar Baseline", parameters={"simd": False, "speed": 100.0}, is_control=True),
            ExperimentTreatment(treatment_id="simd_opt", name="AVX-512 Vectorized", parameters={"simd": True, "speed": 50.0}),
        ]
        exp = designer.design_experiment(
            hypothesis_id=hypo.hypothesis_id,
            treatments=treatments,
            sample_size_per_variant=30,
            experiment_id="exp-simd-01",
        )

        def eval_simd(params: Dict[str, Any]) -> Dict[str, float]:
            base = params.get("speed", 100.0)
            # Add minor noise
            return {"latency_ms": base + (5.0 if not params.get("simd") else 2.0)}

        report = designer.execute_experiment_loop(
            experiment_id="exp-simd-01",
            execution_target_fn=eval_simd,
            max_iterations=30,
        )
        assert report.statistical_significance is True
        assert report.verdict == "HYPOTHESIS_SUPPORTED"
        assert report.winner_treatment_id == "simd_opt"
        assert report.improvement_percent > 30.0
        assert hypo.status == HypothesisStatus.SUPPORTED
        assert hypo.p_value < 0.05

        # Closed-loop formulation of next hypothesis
        next_hypo = designer.generate_closed_loop_next_hypothesis(report)
        assert next_hypo.target_metric == "latency_ms"
        assert "simd_opt" in next_hypo.statement


class TestSkillEvolutionGraph:
    """Tests for capability dependency tracking, drift detection, and generational mutation."""

    def test_dependency_drift_detection(self):
        graph = SkillEvolutionGraph()

        dep_api = CapabilityDependency(
            dependency_id="dep-auth-api",
            name="OAuth2 Auth Service",
            dependency_type=DependencyType.API_ENDPOINT,
            current_version="v1.0.0",
        )
        dep_tool = CapabilityDependency(
            dependency_id="dep-git-tool",
            name="GitCommitTool",
            dependency_type=DependencyType.TOOL,
            current_version="v2.1.0",
        )

        # Register Skill
        skill = graph.register_skill_capability(
            skill_name="auto_commit_hotfix",
            version="1.0.0",
            dependencies=[dep_api, dep_tool],
            parameters={"auto_push": True, "timeout": 30},
            skill_id="skill-commit-01",
        )
        assert skill.status == EvolutionStatus.STABLE
        assert skill.generation == 0

        # External API contract changes
        affected = graph.notify_dependency_update(
            dependency_id="dep-auth-api",
            new_version="v2.0.0",
            new_signature_hash="sha256:8899aabb",
        )
        assert "skill-commit-01" in affected
        assert skill.status == EvolutionStatus.DRIFT_DETECTED

    def test_skill_mutation_benchmarking_and_promotion(self):
        graph = SkillEvolutionGraph()
        skill_gen0 = graph.register_skill_capability(
            skill_name="query_cache_adapter",
            version="1.0.0",
            parameters={"batch_size": 10, "timeout_ms": 500},
            skill_id="skill-cache-v1",
        )
        skill_gen0.benchmark_score = 65.0

        # Mutate to generation 1
        skill_gen1 = graph.mutate_skill(
            skill_id="skill-cache-v1",
            new_parameters={"batch_size": 50, "timeout_ms": 250},
            new_version="2.0.0",
            mutation_notes="Increased batch size to 50 and decreased timeout",
        )
        assert skill_gen1.parent_skill_id == "skill-cache-v1"
        assert skill_gen1.generation == 1
        assert skill_gen1.parameters["batch_size"] == 50
        assert skill_gen1.status == EvolutionStatus.EVOLVING

        # Benchmark and promote
        promoted = graph.benchmark_and_promote(
            skill_id=skill_gen1.skill_id,
            benchmark_score=92.5,
            minimum_threshold=75.0,
        )
        assert promoted.status == EvolutionStatus.PROMOTED
        assert skill_gen0.status == EvolutionStatus.DEPRECATED
        assert graph.active_skills["query_cache_adapter"] == skill_gen1.skill_id

        # Verify lineage
        lineage = graph.get_evolution_lineage(skill_gen1.skill_id)
        assert lineage["ancestors_count"] == 1
        assert lineage["ancestors"][0]["skill_id"] == "skill-cache-v1"


class TestAutonomousExperimentToolGateway:
    """Tests for AutonomousExperimentTool governed execution via UniversalToolGateway."""

    def test_gateway_governed_experiment_workflow(self):
        tool = AutonomousExperimentTool()
        gateway = UniversalToolGateway()
        gateway.register_tool(tool)

        # 1. Provision Synthetic Environment
        req_env = ToolRequest(
            tool_name="autonomous_experiment",
            arguments={"action": "PROVISION_SYNTHETIC_ENV", "name": "ai_mesh_sandbox"},
            caller_agent_id="ExperimentAgent",
        )
        res_env = gateway.execute_request(req_env)
        assert res_env.success is True
        eid = res_env.output["env_id"]

        # 2. Mock API Endpoint
        req_ep = ToolRequest(
            tool_name="autonomous_experiment",
            arguments={
                "action": "MOCK_API_ENDPOINT",
                "env_id": eid,
                "path": "/v1/inference",
                "method": "POST",
                "response_payload": {"tokens": 128, "model": "aurix-flash"},
                "latency_ms": 25.0,
            },
            caller_agent_id="ExperimentAgent",
        )
        res_ep = gateway.execute_request(req_ep)
        assert res_ep.success is True

        # 3. Simulate Request
        req_sim = ToolRequest(
            tool_name="autonomous_experiment",
            arguments={
                "action": "SIMULATE_REQUEST",
                "env_id": eid,
                "path": "/v1/inference",
                "method": "POST",
                "payload": {"prompt": "Analyze system logs"},
            },
            caller_agent_id="ExperimentAgent",
        )
        res_sim = gateway.execute_request(req_sim)
        assert res_sim.success is True
        assert res_sim.output["payload"]["tokens"] == 128

        # 4. Formulate Hypothesis
        req_hypo = ToolRequest(
            tool_name="autonomous_experiment",
            arguments={
                "action": "FORMULATE_HYPOTHESIS",
                "statement": "Increasing parallel thread workers from 2 to 8 cuts execution time by 50%",
                "target_metric": "latency_ms",
                "objective": "MINIMIZE_LATENCY",
                "expected_delta_percent": 30.0,
            },
            caller_agent_id="ExperimentAgent",
        )
        res_hypo = gateway.execute_request(req_hypo)
        assert res_hypo.success is True
        hid = res_hypo.output["hypothesis_id"]

        # 5. Design Experiment
        req_des = ToolRequest(
            tool_name="autonomous_experiment",
            arguments={
                "action": "DESIGN_EXPERIMENT",
                "hypothesis_id": hid,
                "treatments": [
                    {"treatment_id": "c-2", "name": "Control (Workers=2)", "parameters": {"base_latency": 120.0, "concurrency": 2}, "is_control": True},
                    {"treatment_id": "v-8", "name": "Variant (Workers=8)", "parameters": {"base_latency": 120.0, "concurrency": 8}},
                ],
                "sample_size": 20,
            },
            caller_agent_id="ExperimentAgent",
        )
        res_des = gateway.execute_request(req_des)
        assert res_des.success is True
        exp_id = res_des.output["experiment_id"]

        # 6. Run Experiment Loop
        req_run = ToolRequest(
            tool_name="autonomous_experiment",
            arguments={"action": "RUN_EXPERIMENT_LOOP", "experiment_id": exp_id, "max_iterations": 20},
            caller_agent_id="ExperimentAgent",
        )
        res_run = gateway.execute_request(req_run)
        assert res_run.success is True
        assert res_run.output["total_trials"] == 40
        assert res_run.output["statistical_significance"] is True

        # 7. Register and Evolve Skill
        req_reg_skill = ToolRequest(
            tool_name="autonomous_experiment",
            arguments={
                "action": "REGISTER_SKILL_DEPENDENCY",
                "skill_name": "distributed_worker_pool",
                "version": "1.0.0",
                "parameters": {"workers": 2},
            },
            caller_agent_id="ExperimentAgent",
        )
        res_reg = gateway.execute_request(req_reg_skill)
        assert res_reg.success is True
        sid = res_reg.output["skill_id"]

        # 8. Mutate and Promote
        req_mutate = ToolRequest(
            tool_name="autonomous_experiment",
            arguments={
                "action": "MUTATE_SKILL",
                "skill_id": sid,
                "new_parameters": {"workers": 8},
                "new_version": "2.0.0",
            },
            caller_agent_id="ExperimentAgent",
        )
        res_mut = gateway.execute_request(req_mutate)
        assert res_mut.success is True
        mut_sid = res_mut.output["skill_id"]

        req_promote = ToolRequest(
            tool_name="autonomous_experiment",
            arguments={"action": "PROMOTE_SKILL", "skill_id": mut_sid, "benchmark_score": 96.0},
            caller_agent_id="ExperimentAgent",
        )
        res_prom = gateway.execute_request(req_promote)
        assert res_prom.success is True
        assert res_prom.output["status"] == "PROMOTED"
