"""Aurix AI Organization, Knowledge Brain & Expertise Capture Package.

Provides virtual departmental clusters, role hierarchies, cross-department delegation,
human demonstration capture to executable skills, enterprise knowledge graphs,
and automated knowledge staleness/expiration governance.
"""

from aurix.organization.department import (
    Department,
    DepartmentMember,
    DepartmentType,
    DepartmentRole,
)
from aurix.organization.delegation_protocol import (
    InterDepartmentRequest,
    CrossDepartmentRouter,
    RequestPriority,
    RequestStatus,
)
from aurix.organization.knowledge_graph import (
    OrganizationKnowledgeGraph,
    KnowledgeNode,
    KnowledgeEdge,
    NodeType,
    EdgeType,
    AccessLevel,
)
from aurix.organization.expiration_engine import (
    KnowledgeExpirationEngine,
    ExpirationPolicy,
    ReverificationRequest,
    StalenessStatus,
)
from aurix.organization.expertise_capture import (
    ExpertiseCaptureRecorder,
    DemonstrationAnalyzer,
    SkillCompiler,
    SkillReplayEngine,
    ActionType,
    CapturedDemonstration,
    DemonstrationStep,
)
from aurix.organization.organization_brain import OrganizationBrain

__all__ = [
    # Department Hierarchy
    "Department",
    "DepartmentMember",
    "DepartmentType",
    "DepartmentRole",
    "InterDepartmentRequest",
    "CrossDepartmentRouter",
    "RequestPriority",
    "RequestStatus",
    # Knowledge Graph
    "OrganizationKnowledgeGraph",
    "KnowledgeNode",
    "KnowledgeEdge",
    "NodeType",
    "EdgeType",
    "AccessLevel",
    # Expiration Engine
    "KnowledgeExpirationEngine",
    "ExpirationPolicy",
    "ReverificationRequest",
    "StalenessStatus",
    # Expertise Capture
    "ExpertiseCaptureRecorder",
    "DemonstrationAnalyzer",
    "SkillCompiler",
    "SkillReplayEngine",
    "ActionType",
    "CapturedDemonstration",
    "DemonstrationStep",
    # Unified Brain
    "OrganizationBrain",
]
