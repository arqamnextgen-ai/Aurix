"""Demonstration Script for AURIX Milestone 23: Causal Reasoning Graph & Time Machine.

Validates directed causal dependency network modeling, backward root-cause isolation,
Pearl's do-calculus intervention simulation, immutable state snapshotting,
historical time-travel, and automated regression bisection.
"""

import os
import sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.causal.causal_graph import (
    CausalEdgeType,
    CausalNodeType,
    CausalReasoningGraph,
)
from aurix.causal.time_machine import (
    AURIXTimeMachine,
)
from aurix.causal.regression_localizer import (
    RegressionLocalizer,
)
from aurix.tools.causal_tool import CausalReasoningTool


def run_demo() -> None:
    print("================================================================================")
    print("AURIX MILESTONE 23: Causal Reasoning Graph & Time Machine Demonstration")
    print("================================================================================\n")

    # --------------------------------------------------------------------------
    # Stage 1: Constructing Incident Causal Dependency Graph
    # --------------------------------------------------------------------------
    print("[1/5] Building Directed Causal Dependency Graph (Incident Telemetry)")
    graph = CausalReasoningGraph()

    graph.add_node(
        node_id="commit-e49a",
        label="PR #118: Modify token verification in auth middleware",
        node_type=CausalNodeType.CODE_COMMIT,
        observed_severity=8.0,
        metadata={"commit_hash": "e49a21b0", "author": "dev-vikram"},
    )
    graph.add_node(
        node_id="db-deadlock",
        label="PostgreSQL auth_sessions row-level locking spike",
        node_type=CausalNodeType.DATABASE_LOCK,
        observed_severity=8.5,
    )
    graph.add_node(
        node_id="gateway-latency",
        label="API Gateway P99 latency escalates to 4200ms",
        node_type=CausalNodeType.SERVICE_LATENCY_SPIKE,
        observed_severity=7.0,
    )
    graph.add_node(
        node_id="504-burst",
        label="HTTP 504 Gateway Timeout error storm (> 120 req/s)",
        node_type=CausalNodeType.ERROR_BURST,
        observed_severity=9.0,
    )
    graph.add_node(
        node_id="checkout-failure",
        label="Production Customer Checkout Outage",
        node_type=CausalNodeType.OUTAGE,
        observed_severity=9.8,
    )

    graph.add_edge("commit-e49a", "db-deadlock", CausalEdgeType.DIRECT_CAUSE, causal_strength=0.96)
    graph.add_edge("db-deadlock", "gateway-latency", CausalEdgeType.PROPAGATES_TO, causal_strength=0.91)
    graph.add_edge("gateway-latency", "504-burst", CausalEdgeType.TRIGGERED_BY, causal_strength=0.94)
    graph.add_edge("504-burst", "checkout-failure", CausalEdgeType.DIRECT_CAUSE, causal_strength=0.99)

    graph_dict = graph.to_dict()
    print(f"      Total Causal Nodes  : {graph_dict['nodes_count']}")
    print(f"      Total Causal Edges  : {graph_dict['edges_count']}")
    print(f"      Root Cause Hypothesis: commit-e49a -> db-deadlock -> gateway-latency -> 504-burst -> checkout-failure\n")

    # --------------------------------------------------------------------------
    # Stage 2: Backward Causal Root-Cause Inference & Pearl's Intervention
    # --------------------------------------------------------------------------
    print("[2/5] Inferring Root Cause from Observed Symptom & Simulating Do-Intervention")
    rc_report = graph.infer_root_cause("checkout-failure")
    print(f"      Terminal Symptom    : {rc_report.target_symptom_node_id}")
    print(f"      Isolated Root Cause : {rc_report.root_cause_node_id} ({rc_report.root_cause_label})")
    print(f"      Causal Chain Length : {len(rc_report.causal_chain_path)} hops")
    print(f"      Causal Path Sequence: {' -> '.join(rc_report.causal_chain_path)}")
    print(f"      Diagnostic Confidence: {rc_report.root_cause_confidence * 100:.1f}%")
    print(f"      Recommended Remedy  : {rc_report.recommended_mitigation}")

    # Simulating Pearl's do-operator intervention
    intervention = graph.simulate_intervention("commit-e49a")
    print(f"\n      [Pearl's Do-Calculus Intervention]")
    print(f"        Neutralized Node  : {intervention['intervention_label']}")
    print(f"        Relieved Symptoms : {intervention['relieved_downstream_count']} cascade nodes")
    print(f"        Estimated Recovery: {intervention['estimated_recovery_speed_pct']}%\n")

    # --------------------------------------------------------------------------
    # Stage 3: AURIX Time Machine (Historical Snapshots & Time Travel)
    # --------------------------------------------------------------------------
    print("[3/5] AURIX Time Machine: Ingesting Snapshots & Reconstructing Historical State")
    tm = AURIXTimeMachine()

    # Create historical commit sequence
    history = [
        ("c101", "dev-alice", "Initial microservices setup", True),
        ("c102", "dev-bob", "Configure PostgreSQL connection pool", True),
        ("c103", "dev-charlie", "Add Redis session cache", True),
        ("c104", "dev-vikram", "Refactor auth token verification", False),  # <-- Regression introduced!
        ("c105", "dev-alice", "Update README documentation", False),
        ("c106", "dev-bob", "Bump Prometheus telemetry metrics", False),
    ]

    for c_hash, auth, msg, passed in history:
        tm.record_snapshot(
            commit_hash=c_hash,
            author=auth,
            commit_message=msg,
            file_checksums={
                "aurix/auth/token_verifier.py": f"hash_{c_hash}",
                "aurix/core/kernel.py": "hash_stable_001",
            },
            config_parameters={"pool_size": 20, "timeout_sec": 30},
            test_results={"test_auth_token_verification": passed, "test_core_kernel": True},
        )

    print(f"      Snapshots Tracked   : {len(tm.list_timeline())} commits in temporal ledger")

    # Time-travel to healthy historical commit c103
    historical_state = tm.time_travel_to("c103")
    print(f"      Time Travel Target  : {historical_state['commit_hash']} ({historical_state['message']})")
    print(f"      Author              : {historical_state['author']}")
    print(f"      Historical Tests    : {historical_state['test_results']}")
    print(f"      Pool Size at T-3    : {historical_state['config_parameters']['pool_size']} connections\n")

    # --------------------------------------------------------------------------
    # Stage 4: Automated Binary Regression Bisection (Logarithmic Pinpointing)
    # --------------------------------------------------------------------------
    print("[4/5] Automated Binary Regression Bisection (O(log N) Search)")
    bisection = tm.bisect_failure_injection(
        good_identifier="c101",
        bad_identifier="c106",
        target_test_case="test_auth_token_verification",
    )
    print(f"      Search Space Bounds : c101 (GOOD) -> c106 (FAILING)")
    print(f"      Evaluation Steps    : {bisection.steps_evaluated} bisection iterations")
    print(f"      First Bad Commit    : {bisection.first_bad_commit}")
    print(f"      Culprit Author      : {bisection.culprit_author}")
    print(f"      Culprit Message     : \"{bisection.culprit_message}\"")
    print(f"      Injected File Diffs : {bisection.mutated_files}")
    print(f"      Diff Summary        : {bisection.root_cause_diff_summary}\n")

    # --------------------------------------------------------------------------
    # Stage 5: Unified Regression Localizer & Universal Tool Gateway Governance
    # --------------------------------------------------------------------------
    print("[5/5] Unified Failure Localization & Universal Tool Gateway Execution")
    localizer = RegressionLocalizer(causal_graph=graph, time_machine=tm)
    report = localizer.localize_failure(
        target_symptom_node_id="checkout-failure",
        good_commit="c101",
        bad_commit="c106",
        failing_test_name="test_auth_token_verification",
    )
    print(f"      Localization ID     : {report.localization_id}")
    print(f"      Remediation Action  : {report.remediation_action}")
    print(f"      Automated Fix Script: {report.automated_remediation_command}")
    print(f"      Confidence Score    : {report.root_cause_confidence * 100:.1f}%")

    # Universal Tool Gateway Adapter
    gateway_tool = CausalReasoningTool(
        causal_graph=graph,
        time_machine=tm,
        localizer=localizer,
    )
    dry_run_check = gateway_tool.execute(action="INFER_ROOT_CAUSE", symptom_node_id="checkout-failure", dry_run=True)
    live_query = gateway_tool.execute(action="TIME_TRAVEL", identifier="c104")

    print("\n      Universal Tool Gateway Adapter Audit:")
    print(f"        Tool Name         : {gateway_tool.name}")
    print(f"        Risk Tier         : {gateway_tool.risk_tier.value}")
    print(f"        Dry-Run Validation: {dry_run_check.success} ({dry_run_check.output['mode']})")
    print(f"        Reconstructed Pos : {live_query.output['reconstructed_state']['timeline_position']}")

    print("\n================================================================================")
    print("AURIX MILESTONE 23 COMPLETED SUCCESSFULLY: CAUSAL TIME MACHINE OPERATIONAL")
    print("================================================================================")


if __name__ == "__main__":
    run_demo()
