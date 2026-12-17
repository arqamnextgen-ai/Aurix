"""Unit tests for Milestone 23: Causal Reasoning Graph & Time Machine Subsystem.

Verifies causal dependency modeling, root-cause inference, do-operator intervention,
historical snapshot time travel, logarithmic regression bisection, unified failure localization,
and Universal Tool Gateway governance.
"""

import pytest

from aurix.causal.causal_graph import (
    CausalEdgeType,
    CausalNode,
    CausalNodeType,
    CausalReasoningGraph,
)
from aurix.causal.time_machine import (
    AURIXTimeMachine,
    SystemStateSnapshot,
)
from aurix.causal.regression_localizer import (
    RegressionLocalizer,
)
from aurix.tools.causal_tool import CausalReasoningTool
from aurix.security.risk_tiers import RiskTier


def test_causal_graph_construction_and_root_cause_inference():
    """Verifies construction of causal DAG and accurate backward traversal for root-cause isolation."""
    graph = CausalReasoningGraph()

    # 1. Add nodes representing an incident chain
    n_commit = graph.add_node(
        node_id="c_commit_8f",
        label="PR #402: Add unindexed query to user auth",
        node_type=CausalNodeType.CODE_COMMIT,
        observed_severity=7.5,
        metadata={"commit_hash": "8f39a01b", "author": "dev-alice"},
    )
    n_lock = graph.add_node(
        node_id="db_table_lock",
        label="PostgreSQL users table lock contention",
        node_type=CausalNodeType.DATABASE_LOCK,
        observed_severity=8.0,
    )
    n_latency = graph.add_node(
        node_id="api_latency_spike",
        label="API Gateway P99 latency spike > 3500ms",
        node_type=CausalNodeType.SERVICE_LATENCY_SPIKE,
        observed_severity=6.0,
    )
    n_errors = graph.add_node(
        node_id="http_504_errors",
        label="HTTP 504 Gateway Timeout burst",
        node_type=CausalNodeType.ERROR_BURST,
        observed_severity=8.5,
    )
    n_outage = graph.add_node(
        node_id="frontend_degradation",
        label="Customer Checkout Degraded Outage",
        node_type=CausalNodeType.OUTAGE,
        observed_severity=9.0,
    )

    # 2. Connect directed causal edges
    graph.add_edge("c_commit_8f", "db_table_lock", CausalEdgeType.DIRECT_CAUSE, causal_strength=0.95)
    graph.add_edge("db_table_lock", "api_latency_spike", CausalEdgeType.PROPAGATES_TO, causal_strength=0.90)
    graph.add_edge("api_latency_spike", "http_504_errors", CausalEdgeType.TRIGGERED_BY, causal_strength=0.92)
    graph.add_edge("http_504_errors", "frontend_degradation", CausalEdgeType.DIRECT_CAUSE, causal_strength=0.98)

    # 3. Infer root cause from the terminal symptom
    report = graph.infer_root_cause("frontend_degradation")

    assert report.target_symptom_node_id == "frontend_degradation"
    assert report.root_cause_node_id == "c_commit_8f"
    assert "8f39a01b" in report.recommended_mitigation
    assert report.root_cause_confidence > 0.50
    assert report.total_impacted_nodes >= 4
    assert len(report.causal_chain_path) == 5
    assert report.causal_chain_path[0] == "c_commit_8f"
    assert report.causal_chain_path[-1] == "frontend_degradation"


def test_causal_intervention_simulation():
    """Verifies Pearl's do-operator intervention effect on downstream symptom relief."""
    graph = CausalReasoningGraph()

    graph.add_node("root_config", "Bad Config Value", CausalNodeType.CONFIG_MUTATION, observed_severity=8.0)
    graph.add_node("mem_spike", "Memory Spike", CausalNodeType.RESOURCE_SATURATION, observed_severity=7.0)
    graph.add_node("app_crash", "App Crash", CausalNodeType.OUTAGE, observed_severity=9.0)

    graph.add_edge("root_config", "mem_spike", CausalEdgeType.DIRECT_CAUSE)
    graph.add_edge("mem_spike", "app_crash", CausalEdgeType.DIRECT_CAUSE)

    intervention = graph.simulate_intervention("root_config")
    assert intervention["intervention_node"] == "root_config"
    assert intervention["relieved_downstream_count"] == 2
    assert "Memory Spike" in intervention["relieved_symptoms"]
    assert "App Crash" in intervention["relieved_symptoms"]
    assert intervention["estimated_recovery_speed_pct"] > 80.0


def test_time_machine_recording_and_time_travel():
    """Verifies immutable state snapshotting and temporal time-travel reconstruction."""
    tm = AURIXTimeMachine()

    # Record 3 sequential states
    tm.record_snapshot(
        commit_hash="c111",
        author="alice",
        commit_message="Initial baseline commit",
        file_checksums={"aurix/core/engine.py": "hash_v1", "aurix/tools/git.py": "hash_v1"},
        config_parameters={"timeout": 30, "workers": 4},
        test_results={"test_engine": True, "test_tools": True},
    )

    tm.record_snapshot(
        commit_hash="c222",
        author="bob",
        commit_message="Scale workers to 8",
        file_checksums={"aurix/core/engine.py": "hash_v2", "aurix/tools/git.py": "hash_v1"},
        config_parameters={"timeout": 30, "workers": 8},
        test_results={"test_engine": True, "test_tools": True},
    )

    tm.record_snapshot(
        commit_hash="c333",
        author="carol",
        commit_message="Update timeout",
        file_checksums={"aurix/core/engine.py": "hash_v2", "aurix/tools/git.py": "hash_v2"},
        config_parameters={"timeout": 60, "workers": 8},
        test_results={"test_engine": True, "test_tools": True},
    )

    timeline = tm.list_timeline()
    assert len(timeline) == 3

    # Time travel to historical state c111
    historical = tm.time_travel_to("c111")
    assert historical["commit_hash"] == "c111"
    assert historical["author"] == "alice"
    assert historical["config_parameters"]["workers"] == 4
    assert historical["file_checksums"]["aurix/core/engine.py"] == "hash_v1"


def test_time_machine_automated_bisection():
    """Verifies binary search bisection pinpointing the exact failure-injecting commit."""
    tm = AURIXTimeMachine()

    # Create sequence of 6 commits where failure is injected at Commit 4
    commits = [
        ("c001", "dev1", "Initial setup", True),
        ("c002", "dev2", "Add logging", True),
        ("c003", "dev3", "Refactor scheduler", True),
        ("c004", "dev4", "Optimize DB connections", False),  # <-- Regression introduced here!
        ("c005", "dev5", "Fix typo in docs", False),
        ("c006", "dev6", "Bump version", False),
    ]

    for c_hash, auth, msg, passes in commits:
        tm.record_snapshot(
            commit_hash=c_hash,
            author=auth,
            commit_message=msg,
            file_checksums={
                "aurix/db/pool.py": f"hash_{c_hash}",
                "aurix/core/engine.py": "hash_stable",
            },
            test_results={"test_database_connection": passes},
        )

    # Bisect from good commit c001 to bad commit c006
    result = tm.bisect_failure_injection(
        good_identifier="c001",
        bad_identifier="c006",
        target_test_case="test_database_connection",
    )

    assert result.first_bad_commit == "c004"
    assert result.culprit_author == "dev4"
    assert result.culprit_message == "Optimize DB connections"
    assert "aurix/db/pool.py" in result.mutated_files
    assert result.steps_evaluated <= 3  # Log2(6) <= 3 steps


def test_unified_regression_localizer():
    """Verifies end-to-end failure localization linking historical bisection with causal graphs."""
    graph = CausalReasoningGraph()
    graph.add_node("commit_bad", "Buggy commit", CausalNodeType.CODE_COMMIT, observed_severity=8.0, metadata={"commit_hash": "c_bad"})
    graph.add_node("symptom_err", "500 Internal Error", CausalNodeType.ERROR_BURST, observed_severity=9.0)
    graph.add_edge("commit_bad", "symptom_err", CausalEdgeType.DIRECT_CAUSE)

    tm = AURIXTimeMachine()
    tm.record_snapshot("c_good", "alice", "Working commit", test_results={"test_auth": True})
    tm.record_snapshot("c_bad", "mallory", "Break auth token validation", test_results={"test_auth": False})

    localizer = RegressionLocalizer(causal_graph=graph, time_machine=tm)
    report = localizer.localize_failure(
        target_symptom_node_id="symptom_err",
        good_commit="c_good",
        bad_commit="c_bad",
        failing_test_name="test_auth",
    )

    assert report.culprit_commit == "c_bad"
    assert report.culprit_author == "mallory"
    assert "git revert c_bad --no-edit" in report.automated_remediation_command
    assert report.root_cause_confidence > 0.70


def test_causal_tool_gateway():
    """Verifies Universal Tool Gateway integration and dry-run safety for CausalReasoningTool."""
    tool = CausalReasoningTool()
    assert tool.name == "causal_time_machine"
    assert tool.risk_tier == RiskTier.LOW
    assert tool.supports_dry_run is True

    # 1. Dry run
    dry_res = tool.execute(action="INFER_ROOT_CAUSE", symptom_node_id="alert-01", dry_run=True)
    assert dry_res.success is True
    assert dry_res.output["mode"] == "DRY_RUN"

    # 2. Add nodes and edges
    tool.execute(action="ADD_CAUSAL_NODE", node_id="node-a", label="Commit A", node_type="CODE_COMMIT")
    tool.execute(action="ADD_CAUSAL_NODE", node_id="node-b", label="Timeout B", node_type="SERVICE_LATENCY_SPIKE")
    tool.execute(action="ADD_CAUSAL_EDGE", source_id="node-a", target_id="node-b", causal_strength=0.9)

    # 3. Infer root cause
    rc_res = tool.execute(action="INFER_ROOT_CAUSE", symptom_node_id="node-b")
    assert rc_res.success is True
    assert rc_res.output["root_cause_report"]["root_cause_node_id"] == "node-a"

    # 4. Record snapshot and time travel
    snap_res = tool.execute(
        action="RECORD_SNAPSHOT",
        commit_hash="hash-101",
        author="engineer",
        commit_message="Initial",
        test_results={"test_kernel": True},
    )
    assert snap_res.success is True

    tt_res = tool.execute(action="TIME_TRAVEL", identifier="hash-101")
    assert tt_res.success is True
    assert tt_res.output["reconstructed_state"]["commit_hash"] == "hash-101"

    # 5. Record second bad snapshot and bisect
    tool.execute(
        action="RECORD_SNAPSHOT",
        commit_hash="hash-102",
        author="engineer",
        commit_message="Broke kernel",
        test_results={"test_kernel": False},
    )

    bisect_res = tool.execute(
        action="BISECT_FAILURE",
        good_commit="hash-101",
        bad_commit="hash-102",
        failing_test_name="test_kernel",
    )
    assert bisect_res.success is True
    assert bisect_res.output["bisection"]["first_bad_commit"] == "hash-102"
