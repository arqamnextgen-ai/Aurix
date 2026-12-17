"""Cross-Project Dependency Mesh Graph & Breaking Contract Drift Analyzer for Milestone 32.

Constructs multi-repository directed dependency topologies, tracks cross-repo API/RPC
contracts, performs recursive BFS blast radius calculations across codebases, and
flags breaking contract changes and circular dependencies.
"""

from collections import deque
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple


class DependencyProtocol(str, Enum):
    REST_HTTP = "REST_HTTP"
    GRPC_PROTO = "GRPC_PROTO"
    EVENT_STREAM = "EVENT_STREAM"
    SHARED_PACKAGE = "SHARED_PACKAGE"


class DriftSeverity(str, Enum):
    NONE = "NONE"
    NON_BREAKING = "NON_BREAKING"
    BREAKING = "BREAKING"
    CRITICAL_OUTAGE = "CRITICAL_OUTAGE"


@dataclass
class MeshEdge:
    source_repo: str  # Consumer
    target_repo: str  # Provider
    contract_name: str
    protocol: DependencyProtocol
    version_constraint: str = ">=1.0.0"
    is_active: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source_repo": self.source_repo,
            "target_repo": self.target_repo,
            "contract_name": self.contract_name,
            "protocol": self.protocol.value,
            "version_constraint": self.version_constraint,
            "is_active": self.is_active,
        }


@dataclass
class ContractDriftReport:
    contract_name: str
    provider_repo: str
    consumer_repo: str
    severity: DriftSeverity
    details: str
    remediation_suggestion: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "contract_name": self.contract_name,
            "provider_repo": self.provider_repo,
            "consumer_repo": self.consumer_repo,
            "severity": self.severity.value,
            "details": self.details,
            "remediation_suggestion": self.remediation_suggestion,
        }


@dataclass
class CrossRepoBlastRadius:
    initiating_repo: str
    impacted_repos: List[str]
    impact_depth_map: Dict[str, int]
    total_impacted_services: int
    critical_paths: List[List[str]]
    has_circular_dependencies: bool
    circular_cycles: List[List[str]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "initiating_repo": self.initiating_repo,
            "impacted_repos": self.impacted_repos,
            "impact_depth_map": self.impact_depth_map,
            "total_impacted_services": self.total_impacted_services,
            "critical_paths": self.critical_paths,
            "has_circular_dependencies": self.has_circular_dependencies,
            "circular_cycles": self.circular_cycles,
        }


class CrossProjectDependencyMesh:
    """Maintains inter-repository dependency graph and computes change impact."""

    def __init__(self) -> None:
        self.nodes: Set[str] = set()
        self.edges: List[MeshEdge] = []
        # Adjacency maps
        # provider -> consumers (downstream impact)
        self.downstream_adj: Dict[str, Set[str]] = {}
        # consumer -> providers (upstream dependencies)
        self.upstream_adj: Dict[str, Set[str]] = {}

    def add_repository(self, repo_name: str) -> None:
        """Registers a repository node in the mesh."""
        self.nodes.add(repo_name)
        if repo_name not in self.downstream_adj:
            self.downstream_adj[repo_name] = set()
        if repo_name not in self.upstream_adj:
            self.upstream_adj[repo_name] = set()

    def add_dependency(
        self,
        consumer_repo: str,
        provider_repo: str,
        contract_name: str,
        protocol: DependencyProtocol = DependencyProtocol.REST_HTTP,
        version_constraint: str = ">=1.0.0",
    ) -> MeshEdge:
        """Establishes a directed dependency link from consumer to provider."""
        self.add_repository(consumer_repo)
        self.add_repository(provider_repo)

        edge = MeshEdge(
            source_repo=consumer_repo,
            target_repo=provider_repo,
            contract_name=contract_name,
            protocol=protocol,
            version_constraint=version_constraint,
        )
        self.edges.append(edge)

        # Provider's downstream is consumer
        self.downstream_adj[provider_repo].add(consumer_repo)
        # Consumer's upstream is provider
        self.upstream_adj[consumer_repo].add(provider_repo)
        return edge

    def detect_cycles(self) -> List[List[str]]:
        """Detects circular dependency loops between repositories using DFS."""
        visited: Dict[str, int] = {node: 0 for node in self.nodes}  # 0: unvisited, 1: visiting, 2: visited
        cycles: List[List[str]] = []
        path: List[str] = []

        def dfs(curr: str) -> None:
            visited[curr] = 1
            path.append(curr)

            # In terms of dependency cycles: consumer -> provider
            for upstream in self.upstream_adj.get(curr, set()):
                if visited.get(upstream, 0) == 1:
                    # Cycle found
                    cycle_start = path.index(upstream)
                    cycles.append(list(path[cycle_start:]) + [upstream])
                elif visited.get(upstream, 0) == 0:
                    dfs(upstream)

            path.pop()
            visited[curr] = 2

        for node in self.nodes:
            if visited[node] == 0:
                dfs(node)

        return cycles

    def compute_blast_radius(self, modified_repo: str) -> CrossRepoBlastRadius:
        """Computes downstream blast radius using BFS traversal when a repo changes."""
        if modified_repo not in self.nodes:
            self.add_repository(modified_repo)

        impacted: List[str] = []
        depth_map: Dict[str, int] = {}
        queue: deque[Tuple[str, int]] = deque([(modified_repo, 0)])
        visited: Set[str] = {modified_repo}
        critical_paths: List[List[str]] = []

        while queue:
            curr, depth = queue.popleft()
            downstreams = self.downstream_adj.get(curr, set())
            for down in downstreams:
                if down not in visited:
                    visited.add(down)
                    impacted.append(down)
                    depth_map[down] = depth + 1
                    queue.append((down, depth + 1))
                    critical_paths.append([modified_repo, curr, down] if curr != modified_repo else [modified_repo, down])

        cycles = self.detect_cycles()

        return CrossRepoBlastRadius(
            initiating_repo=modified_repo,
            impacted_repos=impacted,
            impact_depth_map=depth_map,
            total_impacted_services=len(impacted),
            critical_paths=critical_paths,
            has_circular_dependencies=len(cycles) > 0,
            circular_cycles=cycles,
        )

    def audit_contract_drift(
        self,
        provider_repo: str,
        modified_contracts: Dict[str, Dict[str, Any]],  # contract_name -> {"status": "MODIFIED/DEPRECATED", ...}
    ) -> List[ContractDriftReport]:
        """Identifies breaking contract drifts affecting dependent consumer repositories."""
        reports: List[ContractDriftReport] = []

        for edge in self.edges:
            if edge.target_repo == provider_repo and edge.contract_name in modified_contracts:
                diff = modified_contracts[edge.contract_name]
                status = diff.get("status", "MODIFIED").upper()

                if status in ("REMOVED", "DEPRECATED"):
                    severity = DriftSeverity.CRITICAL_OUTAGE
                    details = f"Provider '{provider_repo}' removed/deprecated contract '{edge.contract_name}' required by '{edge.source_repo}'."
                    remediation = f"Update consumer '{edge.source_repo}' or implement backward-compatible facade."
                elif status in ("BREAKING", "SCHEMA_CHANGED"):
                    severity = DriftSeverity.BREAKING
                    details = f"Provider '{provider_repo}' modified contract schema '{edge.contract_name}' incompatibly."
                    remediation = f"Regenerate consumer client stubs in '{edge.source_repo}' and run contract tests."
                else:
                    severity = DriftSeverity.NON_BREAKING
                    details = f"Provider '{provider_repo}' updated contract '{edge.contract_name}' backward-compatibly."
                    remediation = "No immediate consumer change required."

                reports.append(
                    ContractDriftReport(
                        contract_name=edge.contract_name,
                        provider_repo=provider_repo,
                        consumer_repo=edge.source_repo,
                        severity=severity,
                        details=details,
                        remediation_suggestion=remediation,
                    )
                )

        return reports
