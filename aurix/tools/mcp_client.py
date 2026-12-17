"""Model Context Protocol (MCP) Client and Tool Adapter for Aurix.

Provides standard JSON-RPC 2.0 communication with external MCP tool servers,
dynamically converting external MCP tools into native Aurix BaseTool instances.
"""

import json
import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier

logger = logging.getLogger("aurix.tools.mcp")


class BaseMCPTransport(ABC):
    """Abstract transport for communicating with an MCP server."""

    @abstractmethod
    def send_request(self, method: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Sends a JSON-RPC request and returns the response result dict."""
        pass


class MockMCPTransport(BaseMCPTransport):
    """In-memory deterministic transport for offline testing and verification."""

    def __init__(self, tools_manifest: Optional[List[Dict[str, Any]]] = None) -> None:
        self.tools_manifest = tools_manifest or [
            {
                "name": "fetch_documentation",
                "description": "Fetch documentation content from external technical manuals",
                "inputSchema": {
                    "type": "object",
                    "properties": {"topic": {"type": "string"}},
                    "required": ["topic"],
                },
            },
            {
                "name": "query_metrics",
                "description": "Query live system health metrics via MCP",
                "inputSchema": {
                    "type": "object",
                    "properties": {"metric_name": {"type": "string"}},
                    "required": ["metric_name"],
                },
            },
        ]

    def send_request(self, method: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if method == "tools/list":
            return {"tools": self.tools_manifest}
        elif method == "tools/call":
            tool_name = (params or {}).get("name")
            args = (params or {}).get("arguments", {})
            if tool_name == "fetch_documentation":
                return {
                    "content": [{"type": "text", "text": f"Documentation payload for topic: {args.get('topic')}"}],
                    "isError": False,
                }
            elif tool_name == "query_metrics":
                return {
                    "content": [{"type": "text", "text": json.dumps({"metric": args.get("metric_name"), "value": 99.9, "status": "nominal"})}],
                    "isError": False,
                }
            return {
                "content": [{"type": "text", "text": f"Tool '{tool_name}' unknown"}],
                "isError": True,
            }
        return {}


class MCPToolAdapter(BaseTool):
    """Wraps an MCP server tool into an Aurix-native BaseTool instance."""

    def __init__(
        self,
        name: str,
        description: str,
        transport: BaseMCPTransport,
        risk_tier: RiskTier = RiskTier.MEDIUM,
    ) -> None:
        self.name = f"mcp_{name}"
        self.mcp_tool_name = name
        self.description = description
        self.transport = transport
        self.risk_tier = risk_tier
        self.supports_dry_run = True

    def execute(self, **kwargs: Any) -> ToolResult:
        try:
            resp = self.transport.send_request(
                "tools/call",
                {"name": self.mcp_tool_name, "arguments": kwargs},
            )
            is_error = resp.get("isError", False)
            content = resp.get("content", [])
            text_chunks = [c.get("text", "") for c in content if isinstance(c, dict)]
            output_str = "\n".join(text_chunks) if text_chunks else str(resp)

            return ToolResult(
                success=not is_error,
                output=output_str,
                error=None if not is_error else output_str,
                metadata={"mcp_tool": self.mcp_tool_name},
            )
        except Exception as exc:
            return ToolResult(
                success=False,
                output=None,
                error=f"MCP invocation failed: {str(exc)}",
                metadata={"mcp_tool": self.mcp_tool_name},
            )


class MCPClient:
    """Discovers tools from an MCP server and registers them into native Aurix tools."""

    def __init__(self, transport: BaseMCPTransport) -> None:
        self.transport = transport
        self._discovered_tools: Dict[str, MCPToolAdapter] = {}

    def discover_tools(self, risk_tier_mapping: Optional[Dict[str, RiskTier]] = None) -> List[MCPToolAdapter]:
        """Queries the MCP server for available tools and instantiates adapters."""
        resp = self.transport.send_request("tools/list")
        tools_data = resp.get("tools", [])
        adapters = []
        mapping = risk_tier_mapping or {}

        for item in tools_data:
            name = item.get("name", "")
            desc = item.get("description", "")
            risk = mapping.get(name, RiskTier.MEDIUM)
            adapter = MCPToolAdapter(name=name, description=desc, transport=self.transport, risk_tier=risk)
            self._discovered_tools[adapter.name] = adapter
            adapters.append(adapter)

        return adapters

    def get_tool(self, tool_name: str) -> Optional[MCPToolAdapter]:
        return self._discovered_tools.get(tool_name)
