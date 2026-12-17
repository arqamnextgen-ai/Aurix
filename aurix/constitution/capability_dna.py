"""Cryptographic Capability DNA & Agent Genome Specification for Milestone 34.

Defines the formal genetic constraints, permissions, operational boundaries, and
cognitive limits of autonomous agents, enforcing pre-execution gene-expression validation.
"""

from dataclasses import dataclass, field
from enum import Enum
import hashlib
import hmac
import json
import uuid
from typing import Any, Dict, List, Optional, Set


class GeneType(str, Enum):
    TOOL_ACCESS = "TOOL_ACCESS"
    TOKEN_BUDGET = "TOKEN_BUDGET"
    TIME_QUOTA = "TIME_QUOTA"
    NETWORK_SCOPE = "NETWORK_SCOPE"
    FS_SCOPE = "FS_SCOPE"
    MAX_CONCURRENCY = "MAX_CONCURRENCY"


@dataclass
class CapabilityGene:
    gene_id: str
    gene_type: GeneType
    name: str
    allowed_values: List[str] = field(default_factory=list)
    numeric_limit: Optional[float] = None
    is_strict: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "gene_id": self.gene_id,
            "gene_type": self.gene_type.value,
            "name": self.name,
            "allowed_values": self.allowed_values,
            "numeric_limit": self.numeric_limit,
            "is_strict": self.is_strict,
        }


@dataclass
class CapabilityDNAProfile:
    dna_id: str
    agent_role: str
    version: str
    authorized_tools: List[str]
    max_tokens_per_step: int
    max_step_seconds: float
    allowed_domains: List[str]
    allowed_path_prefixes: List[str]
    genes: List[CapabilityGene] = field(default_factory=list)
    signature: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dna_id": self.dna_id,
            "agent_role": self.agent_role,
            "version": self.version,
            "authorized_tools": self.authorized_tools,
            "max_tokens_per_step": self.max_tokens_per_step,
            "max_step_seconds": self.max_step_seconds,
            "allowed_domains": self.allowed_domains,
            "allowed_path_prefixes": self.allowed_path_prefixes,
            "genes_count": len(self.genes),
            "genes": [g.to_dict() for g in self.genes],
            "signature": self.signature,
        }


@dataclass
class GeneValidationResult:
    compliant: bool
    violations: List[str] = field(default_factory=list)
    dna_id: str = ""
    agent_role: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "compliant": self.compliant,
            "violations": self.violations,
            "dna_id": self.dna_id,
            "agent_role": self.agent_role,
        }


class CapabilityDNAEngine:
    """Issues and evaluates cryptographically signed Capability DNA profiles."""

    def __init__(self, signing_key: bytes = b"AURIX_CAPABILITY_DNA_SECRET_2026") -> None:
        self.signing_key = signing_key
        self.profiles: Dict[str, CapabilityDNAProfile] = {}

    def _sign_profile(
        self,
        dna_id: str,
        role: str,
        tools: List[str],
        max_tokens: int,
        max_secs: float,
        domains: List[str],
        prefixes: List[str],
    ) -> str:
        canonical = (
            f"{dna_id}:{role}:{sorted(tools)}:{max_tokens}:{max_secs}:{sorted(domains)}:{sorted(prefixes)}"
        )
        return hmac.new(self.signing_key, canonical.encode("utf-8"), hashlib.sha256).hexdigest()

    def synthesize_dna(
        self,
        agent_role: str,
        authorized_tools: List[str],
        max_tokens_per_step: int = 8192,
        max_step_seconds: float = 60.0,
        allowed_domains: Optional[List[str]] = None,
        allowed_path_prefixes: Optional[List[str]] = None,
        custom_genes: Optional[List[CapabilityGene]] = None,
    ) -> CapabilityDNAProfile:
        """Synthesizes and signs a new Capability DNA profile for an agent role."""
        dna_id = f"dna-{uuid.uuid4().hex[:10]}"
        domains = allowed_domains or ["api.aurix.internal", "localhost"]
        prefixes = allowed_path_prefixes or ["/workspace", "/tmp/aurix_sandbox"]

        sig = self._sign_profile(
            dna_id=dna_id,
            role=agent_role,
            tools=authorized_tools,
            max_tokens=max_tokens_per_step,
            max_secs=max_step_seconds,
            domains=domains,
            prefixes=prefixes,
        )

        genes = custom_genes or [
            CapabilityGene(
                gene_id=f"gene-tool-{agent_role}",
                gene_type=GeneType.TOOL_ACCESS,
                name="ToolAuthorizationGene",
                allowed_values=authorized_tools,
            ),
            CapabilityGene(
                gene_id=f"gene-token-{agent_role}",
                gene_type=GeneType.TOKEN_BUDGET,
                name="TokenBudgetGene",
                numeric_limit=float(max_tokens_per_step),
            ),
            CapabilityGene(
                gene_id=f"gene-time-{agent_role}",
                gene_type=GeneType.TIME_QUOTA,
                name="WallClockQuotaGene",
                numeric_limit=max_step_seconds,
            ),
        ]

        profile = CapabilityDNAProfile(
            dna_id=dna_id,
            agent_role=agent_role,
            version="1.0.0",
            authorized_tools=authorized_tools,
            max_tokens_per_step=max_tokens_per_step,
            max_step_seconds=max_step_seconds,
            allowed_domains=domains,
            allowed_path_prefixes=prefixes,
            genes=genes,
            signature=sig,
        )

        self.profiles[agent_role] = profile
        return profile

    def validate_action(
        self,
        agent_role: str,
        tool_name: Optional[str] = None,
        estimated_tokens: int = 0,
        target_domain: Optional[str] = None,
        target_path: Optional[str] = None,
    ) -> GeneValidationResult:
        """Validates a proposed action against the agent's Capability DNA constraints."""
        profile = self.profiles.get(agent_role)
        if not profile:
            return GeneValidationResult(
                compliant=False,
                violations=[f"No Capability DNA profile found for role '{agent_role}'."],
                agent_role=agent_role,
            )

        violations: List[str] = []

        # 1. Tool authorization gene
        if tool_name and tool_name not in profile.authorized_tools:
            violations.append(
                f"DNA Tool Gene Violation: Tool '{tool_name}' not in authorized genome {profile.authorized_tools}."
            )

        # 2. Token budget gene
        if estimated_tokens > profile.max_tokens_per_step:
            violations.append(
                f"DNA Token Gene Violation: Estimated tokens {estimated_tokens} exceeds maximum quota {profile.max_tokens_per_step}."
            )

        # 3. Network domain scope gene
        if target_domain and not any(
            target_domain == d or target_domain.endswith(f".{d}") for d in profile.allowed_domains
        ):
            violations.append(
                f"DNA Network Gene Violation: Target domain '{target_domain}' outside authorized boundary {profile.allowed_domains}."
            )

        # 4. File-system path scope gene
        if target_path and not any(target_path.startswith(pfx) for pfx in profile.allowed_path_prefixes):
            violations.append(
                f"DNA FileSystem Gene Violation: Target path '{target_path}' outside authorized prefixes {profile.allowed_path_prefixes}."
            )

        return GeneValidationResult(
            compliant=len(violations) == 0,
            violations=violations,
            dna_id=profile.dna_id,
            agent_role=agent_role,
        )
