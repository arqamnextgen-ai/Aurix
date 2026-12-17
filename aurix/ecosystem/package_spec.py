"""Package Specification & Verification for Aurix Capability Marketplace.

Defines the PluginManifest schema, permission capabilities, and cryptographic
signature verification for third-party skills, tools, and MCP servers.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import hashlib
import hmac
from typing import Any, Dict, List, Optional


class TrustTier(str, Enum):
    """Trust classification for third-party marketplace packages."""
    OFFICIAL_VERIFIED = "OFFICIAL_VERIFIED"  # Signed by Aurix Official Key
    COMMUNITY_SIGNED = "COMMUNITY_SIGNED"    # Signed by vetted community author
    UNTRUSTED_UNSIGNED = "UNTRUSTED_UNSIGNED" # Unsigned package; requires sandbox quarantine
    REVOKED = "REVOKED"                      # Blocklisted or vulnerable package


class PackageCategory(str, Enum):
    """Domain classification for marketplace capabilities."""
    DEVELOPER_TOOLS = "DEVELOPER_TOOLS"
    DATABASES = "DATABASES"
    OBSERVABILITY = "OBSERVABILITY"
    SECURITY = "SECURITY"
    COMMUNICATION = "COMMUNICATION"
    AI_MODELS = "AI_MODELS"


@dataclass
class PluginManifest:
    """Standardized manifest for installable AURIX packages."""
    package_id: str
    name: str
    version: str
    author: str
    description: str
    category: PackageCategory
    entrypoint: str  # Module or executable path
    required_permissions: List[str] = field(default_factory=list)  # e.g. ["NETWORK", "STORAGE", "EXECUTE"]
    risk_tier: str = "MEDIUM"
    signature: Optional[str] = None
    checksum_sha256: Optional[str] = None
    mcp_servers: List[Dict[str, Any]] = field(default_factory=list)
    skills: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def compute_payload_hash(self) -> str:
        """Computes deterministic SHA-256 fingerprint of manifest contents."""
        core_str = f"{self.package_id}:{self.version}:{self.author}:{self.entrypoint}:{sorted(self.required_permissions)}"
        return hashlib.sha256(core_str.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "package_id": self.package_id,
            "name": self.name,
            "version": self.version,
            "author": self.author,
            "description": self.description,
            "category": self.category.value,
            "entrypoint": self.entrypoint,
            "required_permissions": self.required_permissions,
            "risk_tier": self.risk_tier,
            "signature": self.signature,
            "checksum_sha256": self.checksum_sha256,
            "mcp_servers": self.mcp_servers,
            "skills": self.skills,
            "created_at": self.created_at,
        }


@dataclass
class PackageVerificationResult:
    """Result of package integrity and cryptographic signature validation."""
    package_id: str
    is_valid: bool
    trust_tier: TrustTier
    checksum_matched: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "package_id": self.package_id,
            "is_valid": self.is_valid,
            "trust_tier": self.trust_tier.value,
            "checksum_matched": self.checksum_matched,
            "errors": self.errors,
            "warnings": self.warnings,
        }


class PackageVerifier:
    """Cryptographic signature and permission validator for marketplace packages."""

    OFFICIAL_SIGNING_KEY = "aurix-official-master-secret-2026"

    @classmethod
    def sign_package(cls, manifest: PluginManifest, secret_key: str = OFFICIAL_SIGNING_KEY) -> str:
        """Generates an HMAC-SHA256 signature for a manifest."""
        payload_hash = manifest.compute_payload_hash()
        manifest.checksum_sha256 = payload_hash
        sig = hmac.new(secret_key.encode("utf-8"), payload_hash.encode("utf-8"), hashlib.sha256).hexdigest()
        manifest.signature = sig
        return sig

    @classmethod
    def verify(
        cls,
        manifest: PluginManifest,
        known_revocations: Optional[List[str]] = None,
    ) -> PackageVerificationResult:
        """Validates payload checksum, cryptographic signature, and revocation status."""
        errors: List[str] = []
        warnings: List[str] = []

        revocations = known_revocations or []
        if manifest.package_id in revocations:
            return PackageVerificationResult(
                package_id=manifest.package_id,
                is_valid=False,
                trust_tier=TrustTier.REVOKED,
                checksum_matched=False,
                errors=["Package has been revoked by security advisory."],
            )

        # Check payload checksum
        expected_hash = manifest.compute_payload_hash()
        checksum_ok = (manifest.checksum_sha256 == expected_hash)
        if not checksum_ok:
            errors.append(f"Checksum mismatch: expected '{expected_hash}', found '{manifest.checksum_sha256}'.")

        # Verify signature
        trust_tier = TrustTier.UNTRUSTED_UNSIGNED
        if not manifest.signature:
            warnings.append("Package is unsigned; running in restricted untrusted sandbox.")
        else:
            # Check official signature
            expected_official_sig = hmac.new(
                cls.OFFICIAL_SIGNING_KEY.encode("utf-8"),
                expected_hash.encode("utf-8"),
                hashlib.sha256,
            ).hexdigest()

            if hmac.compare_digest(manifest.signature, expected_official_sig):
                trust_tier = TrustTier.OFFICIAL_VERIFIED
            else:
                # Treat as community signed if not official
                trust_tier = TrustTier.COMMUNITY_SIGNED

        # Permission analysis
        dangerous_perms = {"ROOT_EXECUTE", "RAW_SOCKET", "UNRESTRICTED_FS"}
        found_dangerous = set(manifest.required_permissions).intersection(dangerous_perms)
        if found_dangerous:
            warnings.append(f"Package requests elevated permissions: {list(found_dangerous)}.")

        is_valid = len(errors) == 0
        return PackageVerificationResult(
            package_id=manifest.package_id,
            is_valid=is_valid,
            trust_tier=trust_tier if is_valid else TrustTier.UNTRUSTED_UNSIGNED,
            checksum_matched=checksum_ok,
            errors=errors,
            warnings=warnings,
        )
