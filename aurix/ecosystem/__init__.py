"""Aurix Capability Marketplace & Plugin Ecosystem Package.

Provides package specifications, cryptographic signature verification,
sandboxed dynamic plugin loading, and searchable capability marketplace discovery.
"""

from aurix.ecosystem.package_spec import (
    PluginManifest,
    PackageVerificationResult,
    PackageVerifier,
    TrustTier,
    PackageCategory,
)
from aurix.ecosystem.plugin_loader import (
    PluginStatus,
    InstalledPlugin,
    PluginLoader,
)
from aurix.ecosystem.marketplace_registry import (
    MarketplaceItem,
    MarketplaceRegistry,
)

__all__ = [
    "PluginManifest",
    "PackageVerificationResult",
    "PackageVerifier",
    "TrustTier",
    "PackageCategory",
    "PluginStatus",
    "InstalledPlugin",
    "PluginLoader",
    "MarketplaceItem",
    "MarketplaceRegistry",
]
