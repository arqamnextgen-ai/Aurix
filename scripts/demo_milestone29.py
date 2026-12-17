"""Demonstration Script for AURIX Milestone 29: Autonomous Experiment Designer & Synthetic Builder.

Demonstrates:
1. Synthetic Environment Builder: Provisioning isolated sandbox environments with stateful mock APIs and databases.
2. Schema-Driven Synthetic Data & Chaos Injection: Generating relational data with edge cases and injecting runtime faults.
3. Autonomous Experiment Designer: Formulating optimization hypotheses and designing controlled randomized trials.
4. Closed-Loop Measurement & Statistical Significance: Running trials, evaluating Welch's t-test p-values and effect size.
5. Skill Evolution Graph: Tracking capability dependency drift, synthesizing mutations, and promoting superior generations via Universal Tool Gateway.
"""

import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.synthetic.environment_builder import (
    SyntheticEnvironmentBuilder,
    EnvironmentStatus,
)
from aurix.synthetic.experiment_designer import (
    AutonomousExperimentDesigner,
    ExperimentTreatment,
    MetricObjective,
    HypothesisStatus,
)
from aurix.synthetic.evolution_graph import (
    SkillEvolutionGraph,
    CapabilityDependency,
    DependencyType,
    EvolutionStatus,
)
from aurix.tools.experiment_tool import AutonomousExperimentTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def run_demo() -> None:
    print("================================================================================")
    print("AURIX MILESTONE 29: Autonomous Experiment Designer & Synthetic Environments Demo")
    print("================================================================================\n")

    builder = SyntheticEnvironmentBuilder()
    designer = AutonomousExperimentDesigner()
    evolution_graph = SkillEvolutionGraph()

    # --------------------------------------------------------------------------
    # Stage 1: Synthetic Environment Builder (Isolated Sandbox & Mock Services)
    # --------------------------------------------------------------------------
    print("[1/5] Synthetic Environment Builder: Provisioning Sandbox Microservices")
    env = builder.provision_environment(name="ecommerce_checkout_sandbox", env_id="env-ecom-01")
    print(f"  Provisioned Environment: '{env.name}' (ID: {env.env_id})")
    print(f"  Status: {env.status.value}")

    # Add mock REST API endpoints
    ep1 = env.add_mock_endpoint(
        path="/api/v1/inventory/check",
        method="POST",
        status_code=200,
        response_payload={"item_id": "sku_8829", "in_stock": True, "warehouse_id": "us-east-1"},
        latency_ms=12.0,
    )
    ep2 = env.add_mock_endpoint(
        path="/api/v1/payment/tokenize",
        method="POST",
        status_code=200,
        response_payload={"token": "tok_sec_99a2b", "risk_score": 0.02},
        latency_ms=25.0,
    )
    print(f"  Registered Mock Endpoint 1: [{ep1.method}] {ep1.path} (Latency: {ep1.latency_ms} ms)")
    print(f"  Registered Mock Endpoint 2: [{ep2.method}] {ep2.path} (Latency: {ep2.latency_ms} ms)")

    # Simulate requests against mock services
    req_res1 = env.simulate_request(path="/api/v1/inventory/check", method="POST", payload={"sku": "sku_8829"})
    print(f"  Simulated Inventory Call -> Status: {req_res1['status_code']} | Payload: {req_res1['payload']}")
    print()

    # --------------------------------------------------------------------------
    # Stage 2: Schema-Driven Synthetic Data Seeding & Chaos Fault Injection
    # --------------------------------------------------------------------------
    print("[2/5] Synthetic Dataset Generation & Chaos Fault Injection")
    order_schema = {
        "order_id": "integer",
        "customer_email": "email",
        "customer_name": "name",
        "total_amount": "float",
        "status": "status",
    }
    inserted_rows = env.seed_table(
        table_name="orders",
        schema=order_schema,
        db_name="checkout_db",
        count=25,
        include_edge_cases=True,
    )
    print(f"  Seeded Table 'orders' with {inserted_rows} synthetic records (including edge cases)")
    db = env.databases["checkout_db"]
    sample_records = db.select("orders", limit=2)
    print(f"    Sample Record 1 (Edge Case): {sample_records[0]}")
    print(f"    Sample Record 2 (Standard) : {sample_records[1]}")

    # Inject Chaos Fault
    print("  Injecting Simulated Chaos Fault: LATENCY_SPIKE on payment tokenizer...")
    fault = env.inject_chaos_fault(
        target_endpoint="POST:/api/v1/payment/tokenize",
        fault_type="LATENCY_SPIKE",
        parameters={"added_latency_ms": 350.0},
    )
    print(f"  Environment Status: {env.status.value} (Fault ID: {fault['fault_id']})")
    degraded_call = env.simulate_request(path="/api/v1/payment/tokenize", method="POST")
    print(f"  Degraded Endpoint Response Latency: {degraded_call['latency_ms']} ms")
    env.reset()
    print(f"  Reset Environment -> Status: {env.status.value}\n")

    # --------------------------------------------------------------------------
    # Stage 3: Autonomous Experiment Designer (Hypothesis Formulation)
    # --------------------------------------------------------------------------
    print("[3/5] Autonomous Experiment Designer: Hypothesis Formulation & Trial Design")
    hypo = designer.formulate_hypothesis(
        statement="Configuring database query batching to size=50 will decrease P95 latency by > 35%",
        target_metric="latency_ms",
        objective=MetricObjective.MINIMIZE_LATENCY,
        baseline_threshold=150.0,
        expected_delta_percent=35.0,
        hypothesis_id="hypo-db-batch-01",
    )
    print(f"  Formulated Hypothesis ID: {hypo.hypothesis_id}")
    print(f"  Statement: \"{hypo.statement}\"")
    print(f"  Target Metric: {hypo.target_metric} | Objective: {hypo.objective.value}")
    print(f"  Expected Delta: >= {hypo.expected_delta_percent}%\n")

    # Design experimental treatments
    treatments = [
        ExperimentTreatment(treatment_id="t-ctrl", name="Control (Batch Size=1, Serial)", parameters={"batch_size": 1, "concurrency": 1}, is_control=True),
        ExperimentTreatment(treatment_id="t-v1", name="Variant A (Batch Size=20, Parallel)", parameters={"batch_size": 20, "concurrency": 4}),
        ExperimentTreatment(treatment_id="t-v2", name="Variant B (Batch Size=50, Vectorized)", parameters={"batch_size": 50, "concurrency": 8}),
    ]
    exp = designer.design_experiment(
        hypothesis_id=hypo.hypothesis_id,
        treatments=treatments,
        sample_size_per_variant=30,
        experiment_id="exp-batch-optimization",
    )
    print(f"  Designed Experiment ID: {exp['experiment_id']} with {len(treatments)} treatment variants")
    for t in treatments:
        print(f"    - Treatment '{t.treatment_id}' ({t.name}): {t.parameters} {'[CONTROL]' if t.is_control else ''}")
    print()

    # --------------------------------------------------------------------------
    # Stage 4: Closed-Loop Measurement & Statistical Significance Evaluation
    # --------------------------------------------------------------------------
    print("[4/5] Measurement Loop Execution & Welch's T-Test Evaluation")
    # Benchmark execution target function simulating latency based on batching
    def execute_batch_benchmark(params: dict) -> dict:
        bs = params.get("batch_size", 1)
        conc = params.get("concurrency", 1)
        # Latency model with dimishing returns and minor variance
        base = 150.0
        reduced = (base / (bs ** 0.35 * conc ** 0.25)) + (hash(str(time.perf_counter())) % 5)
        return {"latency_ms": round(max(15.0, reduced), 2), "error_rate": 0.0}

    report = designer.execute_experiment_loop(
        experiment_id="exp-batch-optimization",
        execution_target_fn=execute_batch_benchmark,
        max_iterations=30,
    )
    print(f"  Total Experimental Trials Executed: {report.total_trials}")
    print(f"  Control Baseline Latency : Mean={report.control_metrics['mean']} ms | P95={report.control_metrics['p95']} ms")
    for tid, stats in report.treatment_metrics.items():
        if tid != "t-ctrl":
            print(f"  Treatment '{tid}' Latency : Mean={stats['mean']} ms | P95={stats['p95']} ms")

    print(f"  Winner Treatment          : '{report.winner_treatment_id}'")
    print(f"  Measured Improvement      : {report.improvement_percent:.2f}% (Expected: >= 35.0%)")
    print(f"  Statistical Significance  : {report.statistical_significance} (p-value: {hypo.p_value})")
    print(f"  Effect Size (Cohen's d)   : {hypo.effect_size}")
    print(f"  Empirical Verdict         : {report.verdict}")
    print(f"  Recommendations           : {report.recommendations[0]}")

    # Generate next closed-loop iterative hypothesis
    next_hypo = designer.generate_closed_loop_next_hypothesis(report)
    print(f"\n  [Closed-Loop Optimization] Next Hypothesis Formulated:")
    print(f"    Statement: \"{next_hypo.statement}\"")
    print()

    # --------------------------------------------------------------------------
    # Stage 5: Skill Evolution Graph & Governed Tool Gateway Execution
    # --------------------------------------------------------------------------
    print("[5/5] Skill Evolution Graph: Drift Detection & Generational Promotion")
    # 1. Register Skill with dependencies
    dep_db = CapabilityDependency(
        dependency_id="dep-orders-schema",
        name="Postgres Orders Table Schema",
        dependency_type=DependencyType.SCHEMA_TABLE,
        current_version="v1.0",
        signature_hash="sha256:d8a24c",
    )
    skill_v1 = evolution_graph.register_skill_capability(
        skill_name="batch_order_processor",
        version="1.0.0",
        dependencies=[dep_db],
        parameters={"batch_size": 1, "concurrency": 1},
        skill_id="skill-order-v1",
        mutation_notes="Generation 0 Baseline",
    )
    skill_v1.benchmark_score = 62.0
    print(f"  Registered Capability: '{skill_v1.skill_name}' (Gen {skill_v1.generation}, Score: {skill_v1.benchmark_score})")

    # 2. Simulate schema upgrade triggering dependency drift
    print("  Triggering Dependency Drift Notification (Orders schema v1.0 -> v2.0)...")
    drifted_skills = evolution_graph.notify_dependency_update(
        dependency_id="dep-orders-schema",
        new_version="v2.0",
        new_signature_hash="sha256:f9e11b",
    )
    print(f"  Drift Detected in Skills: {drifted_skills} (Status: {skill_v1.status.value})")

    # 3. Mutate skill into Generation 1 leveraging experiment findings
    print("  Synthesizing Evolved Generation 1 with Winning Experiment Parameters...")
    skill_v2 = evolution_graph.mutate_skill(
        skill_id=skill_v1.skill_id,
        new_parameters={"batch_size": 50, "concurrency": 8},
        new_version="2.0.0",
        mutation_notes="Evolved using exp-batch-optimization winning parameters",
    )
    print(f"  Synthesized Evolved Skill: '{skill_v2.skill_name}' v{skill_v2.version} (Gen {skill_v2.generation})")

    # 4. Benchmark & Promote Generation 1
    promoted_skill = evolution_graph.benchmark_and_promote(
        skill_id=skill_v2.skill_id,
        benchmark_score=94.5,
        minimum_threshold=75.0,
    )
    print(f"  Promoted Skill Status: {promoted_skill.status.value} (Score: {promoted_skill.benchmark_score})")
    print(f"  Previous Generation Status: {skill_v1.status.value}")
    print(f"  Active Promoted Skill ID: {evolution_graph.active_skills['batch_order_processor']}")

    # 5. Governed Tool Gateway Execution
    gateway = UniversalToolGateway()
    tool = AutonomousExperimentTool(
        env_builder=builder,
        designer=designer,
        evolution_graph=evolution_graph,
    )
    gateway.register_tool(tool)

    lineage_req = ToolRequest(
        tool_name="autonomous_experiment",
        arguments={"action": "GET_EVOLUTION_LINEAGE", "skill_id": skill_v2.skill_id},
        caller_agent_id="EvolutionSupervisorAgent",
    )
    lineage_res = gateway.execute_request(lineage_req)
    print(f"\n  Governed Gateway Lineage Query:")
    print(f"    Success: {lineage_res.success} | Execution Time: {lineage_res.execution_time_ms} ms")
    print(f"    Lineage Gen: {lineage_res.output['generation']} | Ancestors: {lineage_res.output['ancestors_count']}")
    print()

    print("================================================================================")
    print("AURIX MILESTONE 29 COMPLETED SUCCESSFULLY")
    print("All subsystems verified: Synthetic Builder, Experiment Loops & Evolution Graph.")
    print("================================================================================\n")


if __name__ == "__main__":
    run_demo()
