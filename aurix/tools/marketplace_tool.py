"""Universal Tool Gateway adapter for Capability Marketplace & Ecosystem.

Provides governed access to marketplace search, package inspection, cryptographic
verification, sandboxed installation, and plugin lifecycle management.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.ecosystem.package_spec import (
    PackageCategory,
    PackageVerifier,
)
from aurix.ecosystem.plugin_loader import PluginLoader
from aurix.ecosystem.marketplace_registry import MarketplaceRegistry


class MarketplaceTool(BaseTool):
    """Tool adapter for AURIX Capability Marketplace operations."""

    name = "marketplace"
    description = (
        "Searches, inspects, cryptographically verifies, installs, and manages "
        "third-party tools, skills, and MCP connectors from the Capability Marketplace."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        registry: Optional[MarketplaceRegistry] = None,
        loader: Optional[PluginLoader] = None,
    ):
        self.registry = registry or MarketplaceRegistry()
        self.loader = loader or PluginLoader()

    def execute(
        self,
        action: str,
        query: Optional[str] = None,
        category: Optional[str] = None,
        package_id: Optional[str] = None,
        min_rating: float = 0.0,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes marketplace operations."""
        act = action.upper()

        try:
            if act == "SEARCH":
                cat = PackageCategory[category.upper()] if category else None
                items = self.registry.search(query=query, category=cat, min_rating=min_rating)
                return ToolResult(
                    success=True,
                    output={
                        "total_results": len(items),
                        "items": [it.to_dict() for it in items],
                    },
                )

            elif act == "INSPECT":
                if not package_id:
                    return ToolResult(success=False, output=None, error="INSPECT requires 'package_id'.")
                item = self.registry.get_item(package_id)
                if not item:
                    return ToolResult(success=False, output=None, error=f"Package '{package_id}' not found in Marketplace.")
                return ToolResult(success=True, output=item.to_dict())

            elif act == "VERIFY":
                if not package_id:
                    return ToolResult(success=False, output=None, error="VERIFY requires 'package_id'.")
                item = self.registry.get_item(package_id)
                if not item:
                    return ToolResult(success=False, output=None, error=f"Package '{package_id}' not found in Marketplace.")
                res = PackageVerifier.verify(item.manifest)
                return ToolResult(success=True, output=res.to_dict())

            elif act == "INSTALL":
                if not package_id:
                    return ToolResult(success=False, output=None, error="INSTALL requires 'package_id'.")
                item = self.registry.get_item(package_id)
                if not item:
                    return ToolResult(success=False, output=None, error=f"Package '{package_id}' not found in Marketplace.")
                installed = self.loader.install(item.manifest)
                self.registry.record_download(package_id)
                return ToolResult(success=True, output=installed.to_dict())

            elif act == "ACTIVATE":
                if not package_id:
                    return ToolResult(success=False, output=None, error="ACTIVATE requires 'package_id'.")
                ok = self.loader.activate(package_id)
                if not ok:
                    return ToolResult(success=False, output=None, error=f"Failed to activate package '{package_id}'. Check trust tier or status.")
                return ToolResult(success=True, output={"package_id": package_id, "status": "ACTIVE"})

            elif act == "DEACTIVATE":
                if not package_id:
                    return ToolResult(success=False, output=None, error="DEACTIVATE requires 'package_id'.")
                ok = self.loader.deactivate(package_id)
                return ToolResult(success=ok, output={"package_id": package_id, "status": "INACTIVE" if ok else "FAILED"})

            elif act == "UNINSTALL":
                if not package_id:
                    return ToolResult(success=False, output=None, error="UNINSTALL requires 'package_id'.")
                ok = self.loader.uninstall(package_id)
                return ToolResult(success=ok, output={"package_id": package_id, "uninstalled": ok})

            elif act == "LIST_INSTALLED":
                installed_list = self.loader.list_installed()
                return ToolResult(
                    success=True,
                    output={
                        "total_installed": len(installed_list),
                        "plugins": [p.to_dict() for p in installed_list],
                    },
                )

            else:
                return ToolResult(
                    success=False, output=None,
                    error=f"Unsupported marketplace action '{action}'.",
                )

        except Exception as exc:
            return ToolResult(success=False, output=None, error=f"Error executing '{action}': {str(exc)}")
