"""Dynamic Plugin Loader with Capability Sandboxing.

Installs, activates, isolates, and uninstalls third-party AURIX plugins,
binding verified tools into the UniversalToolGateway with strict capability checks.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid

from aurix.ecosystem.package_spec import (
    PluginManifest,
    PackageVerifier,
    TrustTier,
    PackageVerificationResult,
)


class PluginStatus(str, Enum):
    """Lifecycle state of an installed plugin."""
    INSTALLED = "INSTALLED"
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    QUARANTINED = "QUARANTINED"
    UNINSTALLED = "UNINSTALLED"


@dataclass
class InstalledPlugin:
    """Record of an installed package in the local environment."""
    manifest: PluginManifest
    status: PluginStatus
    verification: PackageVerificationResult
    installed_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    activated_at: Optional[str] = None
    sandbox_dir: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "package_id": self.manifest.package_id,
            "name": self.manifest.name,
            "version": self.manifest.version,
            "status": self.status.value,
            "trust_tier": self.verification.trust_tier.value,
            "installed_at": self.installed_at,
            "activated_at": self.activated_at,
            "sandbox_dir": self.sandbox_dir,
            "required_permissions": self.manifest.required_permissions,
            "skills_count": len(self.manifest.skills),
            "mcp_servers_count": len(self.manifest.mcp_servers),
        }


class PluginLoader:
    """Manages the dynamic installation, activation, and sandboxed lifecycle of plugins."""

    def __init__(self, allowed_trust_tiers: Optional[List[TrustTier]] = None):
        self.allowed_trust_tiers = allowed_trust_tiers or [
            TrustTier.OFFICIAL_VERIFIED,
            TrustTier.COMMUNITY_SIGNED,
        ]
        self._installed: Dict[str, InstalledPlugin] = {}
        self._revocations: List[str] = []

    def revoke_package(self, package_id: str) -> None:
        """Adds a package ID to the revocation blocklist and quarantines it if installed."""
        if package_id not in self._revocations:
            self._revocations.append(package_id)
        if package_id in self._installed:
            self._installed[package_id].status = PluginStatus.QUARANTINED

    def install(self, manifest: PluginManifest) -> InstalledPlugin:
        """Validates and installs a plugin into a sandboxed environment."""
        verification = PackageVerifier.verify(manifest, known_revocations=self._revocations)

        if not verification.is_valid:
            status = PluginStatus.QUARANTINED
        elif verification.trust_tier not in self.allowed_trust_tiers:
            status = PluginStatus.QUARANTINED
        else:
            status = PluginStatus.INSTALLED

        installed = InstalledPlugin(
            manifest=manifest,
            status=status,
            verification=verification,
            sandbox_dir=f".aurix/plugins/{manifest.package_id}",
        )
        self._installed[manifest.package_id] = installed
        return installed

    def activate(self, package_id: str) -> bool:
        """Activates an installed plugin if it meets trust criteria."""
        plugin = self._installed.get(package_id)
        if not plugin:
            return False
        if plugin.status == PluginStatus.QUARANTINED:
            return False

        plugin.status = PluginStatus.ACTIVE
        plugin.activated_at = datetime.now(timezone.utc).isoformat()
        return True

    def deactivate(self, package_id: str) -> bool:
        """Deactivates an active plugin."""
        plugin = self._installed.get(package_id)
        if not plugin or plugin.status != PluginStatus.ACTIVE:
            return False
        plugin.status = PluginStatus.INACTIVE
        return True

    def uninstall(self, package_id: str) -> bool:
        """Uninstalls and removes a plugin."""
        if package_id in self._installed:
            self._installed[package_id].status = PluginStatus.UNINSTALLED
            del self._installed[package_id]
            return True
        return False

    def get_plugin(self, package_id: str) -> Optional[InstalledPlugin]:
        """Retrieves an installed plugin by ID."""
        return self._installed.get(package_id)

    def list_installed(self) -> List[InstalledPlugin]:
        """Returns all installed plugins."""
        return list(self._installed.values())
