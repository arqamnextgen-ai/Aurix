"""Skill Evolution Graph Subsystem for AURIX.

Maintains capability dependency trees for reusable agent skills, detecting
when external dependencies (APIs, schemas, tools, libraries) mutate, triggering
automated skill mutations, benchmarking generation iterations, and promoting
higher-performing variants with lineage tracing.
"""

from enum import Enum
import hashlib
import time
import uuid
from typing import Any, Dict, List, Optional, Set
from pydantic import BaseModel, Field


class EvolutionStatus(str, Enum):
    """Lifecycle status of a skill node within the evolution graph."""
    STABLE = "STABLE"
    DRIFT_DETECTED = "DRIFT_DETECTED"
    EVOLVING = "EVOLVING"
    BENCHMARKING = "BENCHMARKING"
    PROMOTED = "PROMOTED"
    DEPRECATED = "DEPRECATED"


class DependencyType(str, Enum):
    """Types of underlying dependencies tracked for skills."""
    TOOL = "TOOL"
    API_ENDPOINT = "API_ENDPOINT"
    SCHEMA_TABLE = "SCHEMA_TABLE"
    MODEL_VERSION = "MODEL_VERSION"
    LIBRARY = "LIBRARY"


class CapabilityDependency(BaseModel):
    """An external dependency that a skill relies upon."""
    dependency_id: str
    name: str
    dependency_type: DependencyType
    current_version: str = "1.0.0"
    signature_hash: str = ""
    updated_at: float = Field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dependency_id": self.dependency_id,
            "name": self.name,
            "dependency_type": self.dependency_type.value,
            "current_version": self.current_version,
            "signature_hash": self.signature_hash,
            "updated_at": self.updated_at,
        }


class EvolutionNode(BaseModel):
    """A versioned node in the skill evolution tree."""
    skill_id: str
    skill_name: str
    version: str = "1.0.0"
    parent_skill_id: Optional[str] = None
    generation: int = 0
    dependencies: List[CapabilityDependency] = Field(default_factory=list)
    parameters: Dict[str, Any] = Field(default_factory=dict)
    benchmark_score: float = 0.0
    status: EvolutionStatus = EvolutionStatus.STABLE
    mutation_notes: str = "Initial baseline release"
    created_at: float = Field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "skill_id": self.skill_id,
            "skill_name": self.skill_name,
            "version": self.version,
            "parent_skill_id": self.parent_skill_id,
            "generation": self.generation,
            "dependencies": [d.to_dict() for d in self.dependencies],
            "parameters": self.parameters,
            "benchmark_score": self.benchmark_score,
            "status": self.status.value,
            "mutation_notes": self.mutation_notes,
            "created_at": self.created_at,
        }


class SkillEvolutionGraph:
    """Graph tracking skill dependency lineage, drift detection, and iterative mutation."""

    def __init__(self) -> None:
        self.nodes: Dict[str, EvolutionNode] = {}
        # Mapping: dependency_id -> set of skill_ids that depend on it
        self.dep_to_skills: Dict[str, Set[str]] = {}
        # Mapping: skill_name -> active promoted skill_id
        self.active_skills: Dict[str, str] = {}

    def register_skill_capability(
        self,
        skill_name: str,
        version: str = "1.0.0",
        dependencies: Optional[List[CapabilityDependency]] = None,
        parameters: Optional[Dict[str, Any]] = None,
        parent_skill_id: Optional[str] = None,
        skill_id: Optional[str] = None,
        mutation_notes: str = "Initial baseline release",
    ) -> EvolutionNode:
        """Registers a skill node into the evolution tree."""
        sid = skill_id or f"skill-{uuid.uuid4().hex[:8]}"
        gen = 0
        if parent_skill_id and parent_skill_id in self.nodes:
            gen = self.nodes[parent_skill_id].generation + 1

        deps = dependencies or []
        node = EvolutionNode(
            skill_id=sid,
            skill_name=skill_name,
            version=version,
            parent_skill_id=parent_skill_id,
            generation=gen,
            dependencies=deps,
            parameters=parameters or {},
            status=EvolutionStatus.STABLE,
            mutation_notes=mutation_notes,
        )
        self.nodes[sid] = node

        # Index dependencies
        for d in deps:
            if d.dependency_id not in self.dep_to_skills:
                self.dep_to_skills[d.dependency_id] = set()
            self.dep_to_skills[d.dependency_id].add(sid)

        # Set as active if first of its name
        if skill_name not in self.active_skills:
            self.active_skills[skill_name] = sid

        return node

    def get_skill(self, skill_id: str) -> Optional[EvolutionNode]:
        """Retrieves a skill node by ID."""
        return self.nodes.get(skill_id)

    def notify_dependency_update(
        self,
        dependency_id: str,
        new_version: str,
        new_signature_hash: str = "",
    ) -> List[str]:
        """Detects dependency drift and invalidates/flags affected skill capabilities."""
        affected_skill_ids = list(self.dep_to_skills.get(dependency_id, set()))

        for sid in affected_skill_ids:
            if sid in self.nodes:
                node = self.nodes[sid]
                node.status = EvolutionStatus.DRIFT_DETECTED
                # Update the dependency entry in the node
                for dep in node.dependencies:
                    if dep.dependency_id == dependency_id:
                        dep.current_version = new_version
                        dep.signature_hash = new_signature_hash
                        dep.updated_at = time.time()

        return affected_skill_ids

    def mutate_skill(
        self,
        skill_id: str,
        new_parameters: Dict[str, Any],
        new_version: Optional[str] = None,
        mutation_notes: str = "Automated mutation addressing dependency drift",
    ) -> EvolutionNode:
        """Synthesizes a mutated next-generation skill from an existing skill."""
        if skill_id not in self.nodes:
            raise KeyError(f"Parent skill '{skill_id}' not found.")

        parent = self.nodes[skill_id]
        ver = new_version or f"{parent.version}.evo"
        mutated_sid = f"skill-{uuid.uuid4().hex[:8]}"

        # Merge parameters
        merged_params = parent.parameters.copy()
        merged_params.update(new_parameters)

        mutated_node = EvolutionNode(
            skill_id=mutated_sid,
            skill_name=parent.skill_name,
            version=ver,
            parent_skill_id=skill_id,
            generation=parent.generation + 1,
            dependencies=parent.dependencies.copy(),
            parameters=merged_params,
            status=EvolutionStatus.EVOLVING,
            mutation_notes=mutation_notes,
        )
        self.nodes[mutated_sid] = mutated_node

        # Index dependencies
        for d in mutated_node.dependencies:
            if d.dependency_id not in self.dep_to_skills:
                self.dep_to_skills[d.dependency_id] = set()
            self.dep_to_skills[d.dependency_id].add(mutated_sid)

        return mutated_node

    def benchmark_and_promote(
        self,
        skill_id: str,
        benchmark_score: float,
        minimum_threshold: float = 75.0,
    ) -> EvolutionNode:
        """Evaluates benchmark performance; promotes superior skills and deprecates parent."""
        if skill_id not in self.nodes:
            raise KeyError(f"Skill '{skill_id}' not found.")

        node = self.nodes[skill_id]
        node.benchmark_score = round(benchmark_score, 2)

        parent = self.nodes.get(node.parent_skill_id) if node.parent_skill_id else None
        parent_score = parent.benchmark_score if parent else 0.0

        if benchmark_score >= minimum_threshold and benchmark_score >= parent_score:
            node.status = EvolutionStatus.PROMOTED
            self.active_skills[node.skill_name] = node.skill_id
            if parent:
                parent.status = EvolutionStatus.DEPRECATED
        else:
            node.status = EvolutionStatus.DEPRECATED

        return node

    def get_evolution_lineage(self, skill_id: str) -> Dict[str, Any]:
        """Traces complete ancestral and descendant lineage of a skill."""
        if skill_id not in self.nodes:
            return {}

        target = self.nodes[skill_id]
        # Trace ancestors
        ancestors = []
        curr = target.parent_skill_id
        while curr and curr in self.nodes:
            ancestors.append(self.nodes[curr].to_dict())
            curr = self.nodes[curr].parent_skill_id

        # Find direct children
        children = [
            n.to_dict()
            for n in self.nodes.values()
            if n.parent_skill_id == skill_id
        ]

        return {
            "skill_id": target.skill_id,
            "skill_name": target.skill_name,
            "generation": target.generation,
            "status": target.status.value,
            "benchmark_score": target.benchmark_score,
            "ancestors_count": len(ancestors),
            "ancestors": ancestors,
            "children_count": len(children),
            "children": children,
        }
