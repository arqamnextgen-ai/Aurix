"""Integration tests for Milestone 2: Universal Tool Gateway & Ecosystem."""

import pytest
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest
from aurix.tools.mcp_client import MCPClient, MockMCPTransport
from aurix.tools.browser_tool import BrowserTool, BrowserPolicy
from aurix.tools.doc_tools import DocProcessorTool
from aurix.security.risk_tiers import RiskTier
from aurix.security.approval_queue import ApprovalStatus


def test_m2_gateway_full_ecosystem_integration():
    gateway = UniversalToolGateway()

    # 1. Register DocProcessorTool
    doc_tool = DocProcessorTool()
    gateway.register_tool(doc_tool)

    # 2. Register BrowserTool with domain policy
    browser_tool = BrowserTool(policy=BrowserPolicy(allowed_domains=["github.com"]))
    gateway.register_tool(browser_tool)

    # 3. Register MCP Tools
    mcp_client = MCPClient(MockMCPTransport())
    mcp_tools = mcp_client.discover_tools(risk_tier_mapping={"fetch_documentation": RiskTier.LOW})
    for mcp_tool in mcp_tools:
        gateway.register_tool(mcp_tool)

    # Verify registered tool count
    tool_names = gateway.registry.list_tools()
    assert "doc_processor" in tool_names
    assert "browser_automation" in tool_names
    assert "mcp_fetch_documentation" in tool_names
    assert "mcp_query_metrics" in tool_names

    # Step A: Execute Doc Generation via Gateway
    req_doc = ToolRequest(
        tool_name="doc_processor",
        arguments={
            "action": "GENERATE",
            "doc_format": "MARKDOWN",
            "title": "M2 Gateway Report",
            "sections": {"Status": "Operational"},
        },
    )
    res_doc = gateway.execute_request(req_doc)
    assert res_doc.success is True
    assert "# M2 Gateway Report" in res_doc.output

    # Step B: Execute Browser via Gateway
    req_browser = ToolRequest(
        tool_name="browser_automation",
        arguments={"url": "https://github.com/aurix/core", "action": "NAVIGATE"},
    )
    res_browser = gateway.execute_request(req_browser)
    assert res_browser.success is True
    assert "Successfully navigated" in res_browser.output

    # Step C: Execute MCP Tool via Gateway
    req_mcp = ToolRequest(
        tool_name="mcp_fetch_documentation",
        arguments={"topic": "Universal Tool Gateway"},
    )
    res_mcp = gateway.execute_request(req_mcp)
    assert res_mcp.success is True
    assert "Documentation payload for topic: Universal Tool Gateway" in res_mcp.output

    # Step D: Verify Chained Audit Trail
    audit_chain = gateway.audit_trail.get_chain()
    assert len(audit_chain) >= 3
    for entry in audit_chain:
        assert entry.event_type == "TOOL_GATEWAY_EXECUTE"
        assert len(entry.entry_hash) == 64  # Valid SHA-256 hash length

    # Verify cryptographic integrity of the chain
    assert gateway.audit_trail.verify_chain_integrity() is True
