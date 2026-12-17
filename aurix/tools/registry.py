"""Tool Registry - Central Repository for Tool Discovery and Execution."""

import logging
from typing import Dict, List, Optional
from aurix.tools.base import BaseTool

logger = logging.getLogger("aurix.tools.registry")


class ToolRegistry:
    """Stores, discovers, and manages available tools."""

    def __init__(self) -> None:
        self._tools: Dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        """Registers a tool instance."""
        if tool.name in self._tools:
            logger.warning("Overwriting existing tool registration: '%s'", tool.name)
        self._tools[tool.name] = tool
        logger.info("Registered tool: %s (Risk: %s)", tool.name, tool.risk_tier.value)

    def get(self, name: str) -> Optional[BaseTool]:
        """Retrieves a tool by name."""
        return self._tools.get(name)

    def list_tools(self) -> List[str]:
        """Returns names of all registered tools."""
        return list(self._tools.keys())

    def get_schemas(self, tool_names: Optional[List[str]] = None) -> List[Dict]:
        """Returns schemas for the specified tool names or all registered tools."""
        targets = tool_names if tool_names is not None else list(self._tools.keys())
        schemas = []
        for name in targets:
            if name in self._tools:
                schemas.append(self._tools[name].get_schema())
        return schemas
