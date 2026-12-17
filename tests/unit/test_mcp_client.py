"""Unit tests for aurix.tools.mcp_client."""

from aurix.tools.mcp_client import MCPClient, MockMCPTransport
from aurix.security.risk_tiers import RiskTier


def test_mcp_discovery_and_adapter_execution():
    transport = MockMCPTransport()
    client = MCPClient(transport)

    tools = client.discover_tools(risk_tier_mapping={"fetch_documentation": RiskTier.LOW})
    assert len(tools) == 2

    tool_names = [t.name for t in tools]
    assert "mcp_fetch_documentation" in tool_names
    assert "mcp_query_metrics" in tool_names

    fetch_tool = client.get_tool("mcp_fetch_documentation")
    assert fetch_tool is not None
    assert fetch_tool.risk_tier == RiskTier.LOW

    # Execute adapted tool
    res = fetch_tool.execute(topic="zero_trust_security")
    assert res.success is True
    assert "Documentation payload for topic: zero_trust_security" in res.output


def test_mcp_query_metrics_tool():
    transport = MockMCPTransport()
    client = MCPClient(transport)
    client.discover_tools()

    metrics_tool = client.get_tool("mcp_query_metrics")
    assert metrics_tool is not None

    res = metrics_tool.execute(metric_name="cpu_utilization")
    assert res.success is True
    assert "nominal" in res.output
