"""Capability Marketplace Catalog & Discovery Engine.

Searchable registry of curated official and community plugins, skills,
and Model Context Protocol (MCP) servers.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid

from aurix.ecosystem.package_spec import (
    PluginManifest,
    PackageCategory,
    PackageVerifier,
)


@dataclass
class MarketplaceItem:
    """An entry in the public AURIX Capability Marketplace catalog."""
    manifest: PluginManifest
    downloads_count: int = 0
    rating: float = 4.8
    is_official: bool = True
    deprecation_notice: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "package": self.manifest.to_dict(),
            "downloads_count": self.downloads_count,
            "rating": self.rating,
            "is_official": self.is_official,
            "deprecation_notice": self.deprecation_notice,
        }


class MarketplaceRegistry:
    """Catalog of installable tools, skills, and MCP connectors."""

    def __init__(self, populate_defaults: bool = True):
        self._catalog: Dict[str, MarketplaceItem] = {}
        if populate_defaults:
            self._seed_default_catalog()

    def register_item(self, item: MarketplaceItem) -> MarketplaceItem:
        """Adds a package entry to the marketplace."""
        self._catalog[item.manifest.package_id] = item
        return item

    def get_item(self, package_id: str) -> Optional[MarketplaceItem]:
        """Retrieves a package by ID."""
        return self._catalog.get(package_id)

    def search(
        self,
        query: Optional[str] = None,
        category: Optional[PackageCategory] = None,
        min_rating: float = 0.0,
    ) -> List[MarketplaceItem]:
        """Searches catalog by keyword, domain category, or rating."""
        results = list(self._catalog.values())

        if category:
            results = [item for item in results if item.manifest.category == category]

        if min_rating > 0.0:
            results = [item for item in results if item.rating >= min_rating]

        if query:
            q = query.lower()
            results = [
                item for item in results
                if (
                    q in item.manifest.name.lower()
                    or q in item.manifest.description.lower()
                    or q in item.manifest.author.lower()
                    or q in item.manifest.category.value.lower()
                    or any(q in s.lower() for s in item.manifest.skills)
                )
            ]

        # Sort by popularity
        results.sort(key=lambda x: x.downloads_count, reverse=True)
        return results

    def record_download(self, package_id: str) -> bool:
        """Increments download count for a package."""
        item = self.get_item(package_id)
        if item:
            item.downloads_count += 1
            return True
        return False

    def _seed_default_catalog(self) -> None:
        """Pre-populates verified official plugins and MCP integrations."""
        defaults = [
            (
                PluginManifest(
                    package_id="aurix-k8s-operator",
                    name="Kubernetes Cloud Operator",
                    version="v1.4.0",
                    author="AURIX Official Core",
                    description="Autonomous Kubernetes cluster management, pod diagnostics, and ingress rollouts.",
                    category=PackageCategory.OBSERVABILITY,
                    entrypoint="aurix_plugins.k8s:K8sOperatorTool",
                    required_permissions=["NETWORK", "CLUSTER_READ"],
                    risk_tier="MEDIUM",
                    skills=["k8s-triage", "cluster-scaling"],
                    mcp_servers=[{"name": "k8s-mcp", "command": "aurix-mcp-k8s"}],
                ),
                18400,
                4.9,
                True,
            ),
            (
                PluginManifest(
                    package_id="aurix-postgres-optimizer",
                    name="PostgreSQL Query Tuner & Indexer",
                    version="v2.1.2",
                    author="AURIX Official Core",
                    description="Analyzes EXPLAIN ANALYZE traces and recommends optimal composite indices.",
                    category=PackageCategory.DATABASES,
                    entrypoint="aurix_plugins.postgres:PostgresTunerTool",
                    required_permissions=["DB_READ"],
                    risk_tier="LOW",
                    skills=["sql-tuning", "index-synthesis"],
                ),
                14200,
                4.85,
                True,
            ),
            (
                PluginManifest(
                    package_id="aurix-jira-workflow",
                    name="JIRA Enterprise Sprint Connector",
                    version="v1.2.0",
                    author="Atlassian Community",
                    description="Automated user-story decomposition, ticket status sync, and backlog grooming.",
                    category=PackageCategory.DEVELOPER_TOOLS,
                    entrypoint="aurix_plugins.jira:JiraWorkflowTool",
                    required_permissions=["NETWORK"],
                    risk_tier="LOW",
                    skills=["jira-sync"],
                ),
                9800,
                4.7,
                False,
            ),
        ]

        for manifest, downloads, rating, is_off in defaults:
            PackageVerifier.sign_package(manifest)
            item = MarketplaceItem(
                manifest=manifest,
                downloads_count=downloads,
                rating=rating,
                is_official=is_off,
            )
            self.register_item(item)
