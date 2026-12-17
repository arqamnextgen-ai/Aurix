"""AURIX Cross-Project Intelligence & Simulation Universe Package for Milestone 32."""

from aurix.crossproject.knowledge_compressor import (
    ArchetypePattern,
    CompressedKnowledgeSnapshot,
    ExportedContract,
    MultiRepoKnowledgeCompressor,
    RepositoryProfile,
)
from aurix.crossproject.dependency_mesh import (
    ContractDriftReport,
    CrossProjectDependencyMesh,
    CrossRepoBlastRadius,
    DependencyProtocol,
    DriftSeverity,
    MeshEdge,
)
from aurix.crossproject.simulation_universe import (
    ChaosFaultType,
    ServiceState,
    SimulatedServiceNode,
    SimulatedTransactionTrace,
    SimulationUniverse,
    SimulationUniverseReport,
)

__all__ = [
    "ArchetypePattern",
    "CompressedKnowledgeSnapshot",
    "ExportedContract",
    "MultiRepoKnowledgeCompressor",
    "RepositoryProfile",
    "ContractDriftReport",
    "CrossProjectDependencyMesh",
    "CrossRepoBlastRadius",
    "DependencyProtocol",
    "DriftSeverity",
    "MeshEdge",
    "ChaosFaultType",
    "ServiceState",
    "SimulatedServiceNode",
    "SimulatedTransactionTrace",
    "SimulationUniverse",
    "SimulationUniverseReport",
]
