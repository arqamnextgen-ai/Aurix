"""Unit tests for EnvironmentWorldTool."""

import pytest

from aurix.tools.world_tool import EnvironmentWorldTool
from aurix.security.risk_tiers import RiskTier


def test_environment_world_tool_lifecycle():
    tool = EnvironmentWorldTool()
    assert tool.name == "environment_world"
    assert tool.risk_tier == RiskTier.MEDIUM
    assert tool.supports_dry_run is True

    # 1. Add Node
    res_add = tool.execute(
        action="ADD_NODE",
        node_id="srv-payment",
        node_name="Payment Processing Service",
        node_type="SERVICE",
        status="HEALTHY",
    )
    assert res_add.success is True
    assert res_add.output["id"] == "srv-payment"

    # 2. Add second Node & Edge
    tool.execute(
        action="ADD_NODE",
        node_id="db-payment",
        node_name="Payment Ledger DB",
        node_type="DATABASE",
    )
    res_edge = tool.execute(
        action="ADD_EDGE",
        source_id="srv-payment",
        target_id="db-payment",
        edge_type="DEPENDS_ON",
    )
    assert res_edge.success is True

    # 3. Ingest Signal
    res_sig = tool.execute(
        action="INGEST_SIGNAL",
        signal_source="METRICS_TELEMETRY",
        signal_severity="CRITICAL",
        target_id="db-payment",
        signal_title="Connection Pool Starvation",
    )
    assert res_sig.success is True
    assert res_sig.output["severity"] == "CRITICAL"

    # 4. Calculate Blast Radius
    res_blast = tool.execute(
        action="CALCULATE_BLAST_RADIUS",
        node_id="db-payment",
    )
    assert res_blast.success is True
    assert res_blast.output["total_affected_count"] == 1
    assert res_blast.output["affected_nodes"][0]["id"] == "srv-payment"

    # 5. Graph Summary
    res_sum = tool.execute(action="GRAPH_SUMMARY")
    assert res_sum.success is True
    assert res_sum.output["total_nodes"] == 2
