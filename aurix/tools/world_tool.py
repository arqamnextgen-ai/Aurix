"""Universal Tool Gateway adapter for World and Environment Intelligence.

Provides governed interaction with the live EnvironmentStateGraph,
signal ingestion, blast radius calculation, and trigger evaluation.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.world.environment_graph import (
    EnvironmentStateGraph,
    WorldNode,
    WorldEdge,
    NodeType,
    EdgeType,
    NodeStatus,
)
from aurix.world.signal_fusion import (
    SignalFusionEngine,
    SignalSource,
    SignalSeverity,
)
from aurix.world.trigger_engine import (
    EnvironmentTriggerEngine,
    HealthRule,
)


class EnvironmentWorldTool(BaseTool):
    """Tool adapter for querying and updating world topology and processing environment signals."""

    name = "environment_world"
    description = "Queries world topology, tracks dependency blast radiuses, ingests telemetry signals, and evaluates health triggers."
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        graph: Optional[EnvironmentStateGraph] = None,
        fusion_engine: Optional[SignalFusionEngine] = None,
        trigger_engine: Optional[EnvironmentTriggerEngine] = None,
    ):
        self.graph = graph or EnvironmentStateGraph()
        self.fusion_engine = fusion_engine or SignalFusionEngine(graph=self.graph)
        self.trigger_engine = trigger_engine or EnvironmentTriggerEngine(graph=self.graph)

    def execute(
        self,
        action: str,
        node_id: Optional[str] = None,
        node_name: Optional[str] = None,
        node_type: Optional[str] = None,
        status: Optional[str] = None,
        source_id: Optional[str] = None,
        target_id: Optional[str] = None,
        edge_type: Optional[str] = None,
        signal_source: Optional[str] = None,
        signal_severity: Optional[str] = None,
        signal_title: Optional[str] = None,
        payload: Optional[Dict[str, Any]] = None,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes world graph and signal operations."""
        act = action.upper()

        try:
            if act == "ADD_NODE":
                if not node_id or not node_name or not node_type:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="ADD_NODE requires 'node_id', 'node_name', and 'node_type'.",
                    )
                ntype = NodeType[node_type.upper()]
                nstatus = NodeStatus[status.upper()] if status else NodeStatus.HEALTHY
                node = WorldNode(id=node_id, name=node_name, node_type=ntype, status=nstatus)
                self.graph.add_node(node)
                return ToolResult(success=True, output=node.to_dict())

            elif act == "ADD_EDGE":
                if not source_id or not target_id or not edge_type:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="ADD_EDGE requires 'source_id', 'target_id', and 'edge_type'.",
                    )
                etype = EdgeType[edge_type.upper()]
                edge = WorldEdge(source_id=source_id, target_id=target_id, edge_type=etype)
                self.graph.add_edge(edge)
                return ToolResult(success=True, output=edge.to_dict())

            elif act == "GET_NODE":
                if not node_id:
                    return ToolResult(success=False, output=None, error="GET_NODE requires 'node_id'.")
                node = self.graph.get_node(node_id)
                if not node:
                    return ToolResult(success=False, output=None, error=f"Node '{node_id}' not found.")
                return ToolResult(success=True, output=node.to_dict())

            elif act == "UPDATE_STATUS":
                if not node_id or not status:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="UPDATE_STATUS requires 'node_id' and 'status'.",
                    )
                nstatus = NodeStatus[status.upper()]
                updated = self.graph.update_node_status(node_id, nstatus)
                if not updated:
                    return ToolResult(success=False, output=None, error=f"Node '{node_id}' not found.")
                return ToolResult(success=True, output={"node_id": node_id, "new_status": nstatus.value})

            elif act == "CALCULATE_BLAST_RADIUS":
                if not node_id:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="CALCULATE_BLAST_RADIUS requires 'node_id'.",
                    )
                radius = self.graph.calculate_blast_radius(node_id)
                return ToolResult(success=True, output=radius)

            elif act == "INGEST_SIGNAL":
                if not signal_source or not signal_severity or not target_id or not signal_title:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="INGEST_SIGNAL requires 'signal_source', 'signal_severity', 'target_id', and 'signal_title'.",
                    )
                ssrc = SignalSource[signal_source.upper()]
                ssev = SignalSeverity[signal_severity.upper()]
                sig = self.fusion_engine.ingest_signal(
                    source=ssrc,
                    severity=ssev,
                    target_node_id=target_id,
                    title=signal_title,
                    payload=payload,
                )
                if sig is None:
                    return ToolResult(
                        success=True,
                        output={"deduplicated": True, "message": "Signal deduplicated as duplicate event."},
                    )
                return ToolResult(success=True, output=sig.to_dict())

            elif act == "CORRELATE_INCIDENTS":
                incidents = self.fusion_engine.correlate_incidents()
                return ToolResult(
                    success=True,
                    output={"count": len(incidents), "incidents": [i.to_dict() for i in incidents]},
                )

            elif act == "EVALUATE_TRIGGERS":
                triggers = self.trigger_engine.evaluate_rules()
                return ToolResult(
                    success=True,
                    output={"fired_triggers_count": len(triggers), "triggers": [t.to_dict() for t in triggers]},
                )

            elif act == "GRAPH_SUMMARY":
                summary = self.graph.get_health_summary()
                return ToolResult(success=True, output=summary)

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported action '{action}'.",
                )

        except Exception as e:
            return ToolResult(success=False, output=None, error=f"World tool execution failed: {str(e)}")
