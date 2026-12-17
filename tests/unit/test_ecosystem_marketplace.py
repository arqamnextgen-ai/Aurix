"""Unit tests for Aurix Capability Marketplace & Plugin Ecosystem (Milestone 14).

Validates PluginManifest, PackageVerifier, PluginLoader, MarketplaceRegistry,
and MarketplaceTool.
"""

import pytest
from aurix.ecosystem.package_spec import (
    PluginManifest,
    PackageVerifier,
    TrustTier,
    PackageCategory,
    PackageVerificationResult,
)
from aurix.ecosystem.plugin_loader import (
    PluginLoader,
    PluginStatus,
    InstalledPlugin,
)
from aurix.ecosystem.marketplace_registry import (
    MarketplaceRegistry,
    MarketplaceItem,
)
from aurix.tools.marketplace_tool import MarketplaceTool


class TestPackageVerification:
    """Tests for manifest integrity, signature checking, and permission inspection."""

    def test_official_signing_and_verification(self):
        manifest = PluginManifest(
            package_id="pkg-core-linter",
            name="Official Python Linter",
            version="v1.0.0",
            author="AURIX Core",
            description="Lints python AST",
            category=PackageCategory.DEVELOPER_TOOLS,
            entrypoint="aurix.linter:LinterTool",
            required_permissions=["FILESYSTEM_READ"],
        )
        # Sign with official key
        PackageVerifier.sign_package(manifest)
        assert manifest.signature is not None
        assert manifest.checksum_sha256 is not None

        # Verify
        res = PackageVerifier.verify(manifest)
        assert res.is_valid is True
        assert res.trust_tier == TrustTier.OFFICIAL_VERIFIED
        assert res.checksum_matched is True

    def test_tamper_detection(self):
        manifest = PluginManifest(
            package_id="pkg-tampered",
            name="Tampered Tool",
            version="v1.0.0",
            author="Unknown",
            description="Legit description",
            category=PackageCategory.SECURITY,
            entrypoint="tool:main",
        )
        PackageVerifier.sign_package(manifest)

        # Malicious actor tampers with required permissions after signing
        manifest.required_permissions = ["UNRESTRICTED_FS", "ROOT_EXECUTE"]

        res = PackageVerifier.verify(manifest)
        assert res.is_valid is False
        assert res.checksum_matched is False
        assert len(res.errors) > 0

    def test_revocation_enforcement(self):
        manifest = PluginManifest(
            package_id="pkg-compromised",
            name="Compromised Tool",
            version="v1.0.0",
            author="Hacked Author",
            description="Vulnerable code",
            category=PackageCategory.OBSERVABILITY,
            entrypoint="bad:tool",
        )
        PackageVerifier.sign_package(manifest)

        res = PackageVerifier.verify(manifest, known_revocations=["pkg-compromised"])
        assert res.is_valid is False
        assert res.trust_tier == TrustTier.REVOKED


class TestPluginLoader:
    """Tests for sandboxed dynamic installation, activation, and removal."""

    def test_install_and_lifecycle(self):
        loader = PluginLoader()
        manifest = PluginManifest(
            package_id="pkg-audit-tool",
            name="Audit Tool",
            version="v1.1.0",
            author="AURIX Official Core",
            description="Audit runner",
            category=PackageCategory.SECURITY,
            entrypoint="aurix.audit:AuditTool",
        )
        PackageVerifier.sign_package(manifest)

        installed = loader.install(manifest)
        assert installed.status == PluginStatus.INSTALLED
        assert installed.sandbox_dir == ".aurix/plugins/pkg-audit-tool"

        # Activate
        ok_act = loader.activate("pkg-audit-tool")
        assert ok_act is True
        assert loader.get_plugin("pkg-audit-tool").status == PluginStatus.ACTIVE

        # Deactivate
        ok_deact = loader.deactivate("pkg-audit-tool")
        assert ok_deact is True
        assert loader.get_plugin("pkg-audit-tool").status == PluginStatus.INACTIVE

        # Uninstall
        ok_uninst = loader.uninstall("pkg-audit-tool")
        assert ok_uninst is True
        assert loader.get_plugin("pkg-audit-tool") is None

    def test_untrusted_quarantine(self):
        # Disallow unsigned packages
        loader = PluginLoader(allowed_trust_tiers=[TrustTier.OFFICIAL_VERIFIED])
        unsigned_manifest = PluginManifest(
            package_id="pkg-unsigned-random",
            name="Random Tool",
            version="v0.1.0",
            author="Anonymous",
            description="Unsigned tool",
            category=PackageCategory.DEVELOPER_TOOLS,
            entrypoint="anon:main",
        )

        installed = loader.install(unsigned_manifest)
        assert installed.status == PluginStatus.QUARANTINED

        # Cannot activate quarantined plugin
        assert loader.activate("pkg-unsigned-random") is False


class TestMarketplaceRegistry:
    """Tests for catalog discovery, ratings, and download tracking."""

    def test_catalog_search(self):
        registry = MarketplaceRegistry(populate_defaults=True)

        # Search default catalog
        results = registry.search(query="Kubernetes")
        assert len(results) >= 1
        assert results[0].manifest.package_id == "aurix-k8s-operator"

        # Search by category
        db_tools = registry.search(category=PackageCategory.DATABASES)
        assert len(db_tools) >= 1
        assert any(t.manifest.package_id == "aurix-postgres-optimizer" for t in db_tools)

        # Download tracking
        initial_downloads = results[0].downloads_count
        registry.record_download("aurix-k8s-operator")
        assert registry.get_item("aurix-k8s-operator").downloads_count == initial_downloads + 1


class TestMarketplaceTool:
    """Tests for MarketplaceTool UniversalToolGateway execution."""

    def test_tool_workflow(self):
        tool = MarketplaceTool()

        # 1. Search
        s_res = tool.execute(action="SEARCH", query="postgres")
        assert s_res.success is True
        assert s_res.output["total_results"] >= 1

        # 2. Inspect
        i_res = tool.execute(action="INSPECT", package_id="aurix-postgres-optimizer")
        assert i_res.success is True
        assert i_res.output["package"]["name"] == "PostgreSQL Query Tuner & Indexer"

        # 3. Verify
        v_res = tool.execute(action="VERIFY", package_id="aurix-postgres-optimizer")
        assert v_res.success is True
        assert v_res.output["is_valid"] is True

        # 4. Install
        inst_res = tool.execute(action="INSTALL", package_id="aurix-postgres-optimizer")
        assert inst_res.success is True
        assert inst_res.output["status"] == "INSTALLED"

        # 5. Activate
        act_res = tool.execute(action="ACTIVATE", package_id="aurix-postgres-optimizer")
        assert act_res.success is True
        assert act_res.output["status"] == "ACTIVE"

        # 6. List installed
        l_res = tool.execute(action="LIST_INSTALLED")
        assert l_res.success is True
        assert l_res.output["total_installed"] >= 1

    def test_tool_dry_run(self):
        tool = MarketplaceTool()
        dry_res = tool.dry_run(action="SEARCH")
        assert dry_res.success is True
        assert dry_res.dry_run is True
