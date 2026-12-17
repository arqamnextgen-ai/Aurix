"""Versioned Agent Registry and Lifecycle Manager for Aurix.

Manages agent versioning, promotions, skill bindings, and instant rollback
capabilities across dynamic specialized agents.
"""

import time
import logging
from enum import Enum
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field

from aurix.agent_factory.spec import AgentSpec

logger = logging.getLogger("aurix.agent_factory.registry")


class AgentLifecycleStatus(str, Enum):
    """Lifecycle stages of a dynamic agent."""
    EXPERIMENTAL = "EXPERIMENTAL"
    TESTED = "TESTED"
    PROMOTED = "PROMOTED"
    DEPRECATED = "DEPRECATED"


class VersionedAgentRecord(BaseModel):
    """Catalog entry tracking an agent version, evaluation score, and skills."""
    role_name: str
    version: str
    spec: AgentSpec
    status: AgentLifecycleStatus = AgentLifecycleStatus.EXPERIMENTAL
    skills: List[str] = Field(default_factory=list)
    evaluation_score: float = 0.0
    created_at: float = Field(default_factory=time.time)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DynamicAgentRegistry:
    """Stores versioned agent specifications, enabling promotions and rollback."""

    def __init__(self) -> None:
        # role_name -> version -> VersionedAgentRecord
        self._catalog: Dict[str, Dict[str, VersionedAgentRecord]] = {}
        # role_name -> latest_promoted_version
        self._active_versions: Dict[str, str] = {}

    def register(
        self,
        spec: AgentSpec,
        version: str = "1.0.0",
        skills: Optional[List[str]] = None,
        status: AgentLifecycleStatus = AgentLifecycleStatus.EXPERIMENTAL,
    ) -> VersionedAgentRecord:
        """Registers a new agent version in the catalog."""
        role = spec.role_name
        if role not in self._catalog:
            self._catalog[role] = {}

        record = VersionedAgentRecord(
            role_name=role,
            version=version,
            spec=spec,
            status=status,
            skills=skills or [],
        )
        self._catalog[role][version] = record

        # If it's the first version or already promoted, mark as active
        if role not in self._active_versions or status == AgentLifecycleStatus.PROMOTED:
            self._active_versions[role] = version

        logger.info("Registered agent %s v%s (Status: %s)", role, version, status.value)
        return record

    def promote(self, role_name: str, version: str) -> bool:
        """Promotes an agent version to PROMOTED and sets it as the active version."""
        if role_name in self._catalog and version in self._catalog[role_name]:
            record = self._catalog[role_name][version]
            record.status = AgentLifecycleStatus.PROMOTED
            self._active_versions[role_name] = version
            logger.info("Promoted %s v%s to ACTIVE production status", role_name, version)
            return True
        return False

    def rollback(self, role_name: str, target_version: str) -> bool:
        """Rolls back the active version to an earlier tested/promoted version."""
        if role_name in self._catalog and target_version in self._catalog[role_name]:
            self._active_versions[role_name] = target_version
            logger.warning("Rolled back active version of %s to v%s", role_name, target_version)
            return True
        return False

    def get_active(self, role_name: str) -> Optional[VersionedAgentRecord]:
        """Retrieves the active/promoted version of an agent."""
        ver = self._active_versions.get(role_name)
        if ver and role_name in self._catalog:
            return self._catalog[role_name].get(ver)
        return None

    def get_version(self, role_name: str, version: str) -> Optional[VersionedAgentRecord]:
        """Retrieves a specific version of an agent."""
        return self._catalog.get(role_name, {}).get(version)

    def list_roles(self) -> List[str]:
        """Returns all registered agent roles."""
        return list(self._catalog.keys())
