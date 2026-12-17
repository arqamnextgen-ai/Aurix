"""AURIX ASI-Oriented Research & Formal Containment Subsystem (Milestone 41).

Provides formal mathematical containment verification, recursive self-improvement
safety interlocks, and cryptographically chained hyper-governance protocols.
"""

from aurix.containment.formal_verifier import (
    FormalMathematicalVerifier,
    ContainmentBoundType,
    FormalContainmentBound,
    FormalVerificationAudit,
)
from aurix.containment.recursive_interlock import (
    RecursiveSafetyInterlock,
    RecursiveMutationTier,
    MutationProposal,
    InterlockVerdict,
)
from aurix.containment.hyper_governance import (
    HyperGovernanceProtocol,
    GovernancePrinciple,
    GovernanceAuditEntry,
    HyperGovernanceReport,
)

__all__ = [
    "FormalMathematicalVerifier",
    "ContainmentBoundType",
    "FormalContainmentBound",
    "FormalVerificationAudit",
    "RecursiveSafetyInterlock",
    "RecursiveMutationTier",
    "MutationProposal",
    "InterlockVerdict",
    "HyperGovernanceProtocol",
    "GovernancePrinciple",
    "GovernanceAuditEntry",
    "HyperGovernanceReport",
]
