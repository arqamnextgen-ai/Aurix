"""AURIX Digital Twin & State Modeling Subsystem.

Provides continuous synchronized virtual representation of repositories,
multi-cloud infrastructure, and collaborative team state with automated
cross-dimensional drift detection and reconciliation.
"""

from aurix.twin.repo_mirror import (
    RepoFileNode,
    GitBranchState,
    RepositoryStateMirror,
)
from aurix.twin.cloud_shadow import (
    CloudProvider,
    ResourceType,
    CloudResource,
    CloudInfrastructureShadow,
)
from aurix.twin.team_shadow import (
    MemberAvailability,
    TeamMemberShadow,
    TeamWorkShadow,
)
from aurix.twin.sync_engine import (
    DriftType,
    StateDriftEvent,
    ContinuousSyncEngine,
)

__all__ = [
    "RepoFileNode",
    "GitBranchState",
    "RepositoryStateMirror",
    "CloudProvider",
    "ResourceType",
    "CloudResource",
    "CloudInfrastructureShadow",
    "MemberAvailability",
    "TeamMemberShadow",
    "TeamWorkShadow",
    "DriftType",
    "StateDriftEvent",
    "ContinuousSyncEngine",
]
