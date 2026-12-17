"""Universal Tool Gateway adapter for Causal Reasoning Graph & Time Machine Subsystem.

Provides governed access to causal dependency modeling, root-cause isolation,
historical system state time-travel, and automated regression bisection.
"""

from typing import Any, Dict, List, Optional
import uuid

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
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


class CausalReasoningTool(BaseTool):
    """Tool adapter for Causal Reasoning Graph and Time Machine regression bisection."""

    name = "causal_time_machine"
    description = (
        "Constructs causal dependency graphs, traces root-cause failure pathways, "
        "time-travels across historical repo/system snapshots, and bisects exact regression injections."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(
        self,
        causal_graph: Optional[CausalReasoningGraph] = None,
        time_machine: Optional[AURIXTimeMachine] = None,
        localizer: Optional[RegressionLocalizer] = None,
    ):
        self.causal_graph = causal_graph or CausalReasoningGraph()
        self.time_machine = time_machine or AURIXTimeMachine()
        self.localizer = localizer or RegressionLocalizer(
            causal_graph=self.causal_graph,
            time_machine=self.time_machine,
        )

    def execute(
        self,
        action: str,
        node_id: Optional[str] = None,
        label: Optional[str] = None,
        node_type: Optional[str] = None,
        observed_severity: float = 1.0,
        source_id: Optional[str] = None,
        target_id: Optional[str] = None,
        edge_type: Optional[str] = None,
        causal_strength: float = 0.85,
        symptom_node_id: Optional[str] = None,
        commit_hash: Optional[str] = None,
        author: str = "aurix-system",
        commit_message: str = "Automated snapshot",
        file_checksums: Optional[Dict[str, str]] = None,
        config_parameters: Optional[Dict[str, Any]] = None,
        test_results: Optional[Dict[str, bool]] = None,
        good_commit: Optional[str] = None,
        bad_commit: Optional[str] = None,
        failing_test_name: Optional[str] = None,
        identifier: Optional[str] = None,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes governed causal reasoning or time travel operations."""
        act = (action or "").upper()
        is_dry = dry_run or kwargs.get("dry_run", False)

        if is_dry:
            return ToolResult(
                success=True,
                output={
                    "mode": "DRY_RUN",
                    "action": act,
                    "target": symptom_node_id or node_id or commit_hash or identifier,
                    "simulated_outcome": "Governed action validated by Causal Firewall without system state mutation.",
                },
                dry_run=True,
                metadata={"dry_run": True},
            )

        try:
            if act == "ADD_CAUSAL_NODE":
                nid = node_id or f"node-{uuid.uuid4().hex[:6]}"
                ntype = CausalNodeType(node_type) if node_type else CausalNodeType.CODE_COMMIT
                node = self.causal_graph.add_node(
                    node_id=nid,
                    label=label or nid,
                    node_type=ntype,
                    observed_severity=observed_severity,
                )
                return ToolResult(
                    success=True,
                    output={"node": node.to_dict()},
                    metadata={"node_id": nid},
                )

            elif act == "ADD_CAUSAL_EDGE":
                if not source_id or not target_id:
                    return ToolResult(success=False, output=None, error="Parameters 'source_id' and 'target_id' are required.")

                etype = CausalEdgeType(edge_type) if edge_type else CausalEdgeType.DIRECT_CAUSE
                edge = self.causal_graph.add_edge(
                    source_id=source_id,
                    target_id=target_id,
                    edge_type=etype,
                    causal_strength=causal_strength,
                )
                return ToolResult(
                    success=True,
                    output={"edge": edge.to_dict()},
                    metadata={"source_id": source_id, "target_id": target_id},
                )

            elif act == "INFER_ROOT_CAUSE":
                sym_id = symptom_node_id or node_id
                if not sym_id:
                    return ToolResult(success=False, output=None, error="Parameter 'symptom_node_id' is required.")

                report = self.causal_graph.infer_root_cause(sym_id)
                return ToolResult(
                    success=True,
                    output={"root_cause_report": report.to_dict()},
                    metadata={"root_cause_node_id": report.root_cause_node_id},
                )

            elif act == "SIMULATE_INTERVENTION":
                nid = node_id or source_id
                if not nid:
                    return ToolResult(success=False, output=None, error="Parameter 'node_id' is required.")

                res = self.causal_graph.simulate_intervention(nid)
                return ToolResult(
                    success=True,
                    output=res,
                    metadata={"intervention_node": nid},
                )

            elif act == "RECORD_SNAPSHOT":
                chash = commit_hash or f"commit-{uuid.uuid4().hex[:8]}"
                snap = self.time_machine.record_snapshot(
                    commit_hash=chash,
                    author=author,
                    commit_message=commit_message,
                    file_checksums=file_checksums,
                    config_parameters=config_parameters,
                    test_results=test_results,
                )
                return ToolResult(
                    success=True,
                    output={"snapshot": snap.to_dict()},
                    metadata={"commit_hash": chash},
                )

            elif act == "TIME_TRAVEL":
                target_ident = identifier or commit_hash
                if not target_ident:
                    return ToolResult(success=False, output=None, error="Parameter 'identifier' or 'commit_hash' is required.")

                state = self.time_machine.time_travel_to(target_ident)
                return ToolResult(
                    success=True,
                    output={"reconstructed_state": state},
                    metadata={"identifier": target_ident},
                )

            elif act == "BISECT_FAILURE":
                if not good_commit or not bad_commit or not failing_test_name:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="Parameters 'good_commit', 'bad_commit', and 'failing_test_name' are required.",
                    )

                bisection = self.time_machine.bisect_failure_injection(
                    good_identifier=good_commit,
                    bad_identifier=bad_commit,
                    target_test_case=failing_test_name,
                )
                return ToolResult(
                    success=True,
                    output={"bisection": bisection.to_dict()},
                    metadata={"first_bad_commit": bisection.first_bad_commit},
                )

            elif act == "LOCALIZE_REGRESSION":
                sym_id = symptom_node_id or node_id or "error_burst"
                if not good_commit or not bad_commit or not failing_test_name:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="Parameters 'good_commit', 'bad_commit', and 'failing_test_name' are required.",
                    )

                loc_report = self.localizer.localize_failure(
                    target_symptom_node_id=sym_id,
                    good_commit=good_commit,
                    bad_commit=bad_commit,
                    failing_test_name=failing_test_name,
                )
                return ToolResult(
                    success=True,
                    output={"localization_report": loc_report.to_dict()},
                    metadata={"culprit_commit": loc_report.culprit_commit},
                )

            elif act == "LIST_TIMELINE":
                timeline = self.time_machine.list_timeline()
                return ToolResult(
                    success=True,
                    output={"timeline": timeline, "count": len(timeline)},
                )

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported causal action: '{act}'. Valid actions: ADD_CAUSAL_NODE, ADD_CAUSAL_EDGE, INFER_ROOT_CAUSE, SIMULATE_INTERVENTION, RECORD_SNAPSHOT, TIME_TRAVEL, BISECT_FAILURE, LOCALIZE_REGRESSION, LIST_TIMELINE",
                )

        except Exception as ex:
            return ToolResult(success=False, output=None, error=str(ex))
