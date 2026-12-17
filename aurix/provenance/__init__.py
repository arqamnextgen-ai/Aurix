"""AURIX Milestone 25: Knowledge Provenance & Reality Verification Subsystem.

Combines cryptographic W3C PROV Merkle data lineage tracking, independent ground-truth
reality verification, and multi-agent competitive benchmarking.
"""

from aurix.provenance.provenance_graph import (
    KnowledgeProvenanceGraph,
    LineageTrace,
    ProvenanceEdge,
    ProvenanceEdgeType,
    ProvenanceNode,
    ProvenanceNodeType,
)
from aurix.provenance.reality_verifier import (
    ClaimVerificationStatus,
    FactualClaim,
    RealityVerifier,
    VerificationVerdict,
)
from aurix.provenance.competition_arena import (
    AgentCompetitionArena,
    ArenaCompetitionResult,
    CandidateSolution,
)

__all__ = [
    "KnowledgeProvenanceGraph",
    "LineageTrace",
    "ProvenanceEdge",
    "ProvenanceEdgeType",
    "ProvenanceNode",
    "ProvenanceNodeType",
    "ClaimVerificationStatus",
    "FactualClaim",
    "RealityVerifier",
    "VerificationVerdict",
    "AgentCompetitionArena",
    "ArenaCompetitionResult",
    "CandidateSolution",
]
