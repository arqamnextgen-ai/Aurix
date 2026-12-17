"""Aurix Milestone 14 Demo: Capability Marketplace & Plugin Ecosystem.

Demonstrates:
1. Public marketplace catalog search across tools, skills, and MCP connectors
2. Cryptographic signature and SHA-256 payload checksum verification
3. Tamper detection and security advisory revocation enforcement
4. Sandboxed dynamic plugin installation, activation, and removal
5. UniversalToolGateway governed execution boundary
"""

import sys
import os
import json

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.ecosystem.package_spec import (
    PluginManifest,
    PackageVerifier,
    TrustTier,
    PackageCategory,
)
from aurix.ecosystem.plugin_loader import PluginLoader
from aurix.ecosystem.marketplace_registry import MarketplaceRegistry
from aurix.tools.marketplace_tool import MarketplaceTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def main():
    print("=" * 80)
    print(" AURIX M14: CAPABILITY MARKETPLACE & PLUGIN ECOSYSTEM DEMO")
    print("=" * 80)

    # 1. Initialize Marketplace & Search Catalog
    print("\n[Step 1] Exploring AURIX Capability Marketplace Catalog...")
    registry = MarketplaceRegistry(populate_defaults=True)

    catalog_items = registry.search()
    print(f" -> Found {len(catalog_items)} packages in default catalog:")
    for item in catalog_items:
        m = item.manifest
        print(f"    * [{m.package_id:<26}] {m.name:<32} (Rating: {item.rating}/5.0, Downloads: {item.downloads_count:,})")
        print(f"      Category: {m.category.value} | Perms: {m.required_permissions} | MCP: {len(m.mcp_servers)} servers")

    # 2. Cryptographic Verification & Tamper Detection
    print("\n[Step 2] Cryptographic Signature & Integrity Verification...")
    target_pkg = registry.get_item("aurix-k8s-operator")
    assert target_pkg is not None

    print(f" -> Verifying Official Package: '{target_pkg.manifest.name}'...")
    ver_result = PackageVerifier.verify(target_pkg.manifest)
    print(f"    Valid: {ver_result.is_valid} | Trust Tier: {ver_result.trust_tier.value} | Checksum Matched: {ver_result.checksum_matched}")
    print(f"    Signature: {target_pkg.manifest.signature[:32]}...")

    # Tamper demonstration
    print("\n -> Demonstrating Tamper Protection (Injecting unapproved ROOT_EXECUTE permission)...")
    tampered_manifest = PluginManifest(
        package_id=target_pkg.manifest.package_id,
        name=target_pkg.manifest.name,
        version=target_pkg.manifest.version,
        author=target_pkg.manifest.author,
        description=target_pkg.manifest.description,
        category=target_pkg.manifest.category,
        entrypoint=target_pkg.manifest.entrypoint,
        required_permissions=["ROOT_EXECUTE", "RAW_SOCKET"],  # Tampered!
        signature=target_pkg.manifest.signature,              # Old signature
        checksum_sha256=target_pkg.manifest.checksum_sha256,
    )
    tamper_result = PackageVerifier.verify(tampered_manifest)
    print(f"    Verification Passed: {tamper_result.is_valid} (Blocked!)")
    print(f"    Errors Detected:     {tamper_result.errors}")

    # 3. Dynamic Sandboxed Installation & Activation
    print("\n[Step 3] Sandboxed Plugin Installation & Dynamic Lifecycle...")
    loader = PluginLoader()

    print(f" -> Installing '{target_pkg.manifest.package_id}' into isolated sandbox...")
    installed_plugin = loader.install(target_pkg.manifest)
    print(f"    Status:      {installed_plugin.status.value}")
    print(f"    Sandbox Dir: {installed_plugin.sandbox_dir}")
    print(f"    Trust Tier:  {installed_plugin.verification.trust_tier.value}")

    # Activation
    print(" -> Activating plugin for agent use...")
    activated = loader.activate(target_pkg.manifest.package_id)
    print(f"    Activation Success: {activated} | State: {loader.get_plugin(target_pkg.manifest.package_id).status.value}")

    # Deactivation
    print(" -> Safely deactivating plugin...")
    deactivated = loader.deactivate(target_pkg.manifest.package_id)
    print(f"    Deactivation Success: {deactivated} | State: {loader.get_plugin(target_pkg.manifest.package_id).status.value}")

    # 4. Universal Tool Gateway Integration
    print("\n[Step 4] Universal Tool Gateway Governed Execution...")
    gateway = UniversalToolGateway()
    marketplace_tool = MarketplaceTool(registry=registry, loader=loader)
    gateway.register_tool(marketplace_tool)

    req = ToolRequest(
        tool_name="marketplace",
        arguments={"action": "SEARCH", "query": "Database"},
    )
    tool_res = gateway.execute_request(req)
    print(f" -> Tool Gateway Execution: Success={tool_res.success}, Time={tool_res.execution_time_ms}ms")
    print(f" -> Discovered Database Tools: {tool_res.output['total_results']}")
    for hit in tool_res.output["items"]:
        print(f"    * {hit['package']['name']} by {hit['package']['author']}")

    print("\n" + "=" * 80)
    print(" AURIX M14 CAPABILITY MARKETPLACE DEMO COMPLETED!")
    print("=" * 80)


if __name__ == "__main__":
    main()
