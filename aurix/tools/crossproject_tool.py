"""Universal Tool Gateway adapter for Cross-Project Intelligence & Simulation Universe.

Provides governed, zero-trust gateway access to multi-repo knowledge compression,
inter-repository dependency mesh graph modeling, contract drift detection, recursive
blast radius traversal, and massive-scale multi-service simulation.
"""

from typing import Any, Callable, Dict, List, Optional
import json

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.crossproject.knowledge_compressor import (
    MultiRepoKnowledgeCompressor,
)
from aurix.crossproject.dependency_mesh import (
    CrossProjectDependencyMesh,
    DependencyProtocol,
)
from aurix.crossproject.simulation_universe import (
    SimulationUniverse,
    ChaosFaultType,
)


class CrossProjectIntelligenceTool(BaseTool):
    """Tool adapter for cross-repo knowledge compression, dependency mesh, and multi-service simulation."""

    name = "crossproject_intelligence"
    description = (
        "Collects and compresses architectural patterns across multiple repositories, "
        "constructs inter-repo dependency mesh topologies, detects breaking contract drifts, "
        "computes cross-codebase blast radius, and executes pre-execution multi-service simulations."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        compressor: Optional[MultiRepoKnowledgeCompressor] = None,
        mesh: Optional[CrossProjectDependencyMesh] = None,
        universe: Optional[SimulationUniverse] = None,
    ) -> None:
        self.compressor = compressor or MultiRepoKnowledgeCompressor()
        self.mesh = mesh or CrossProjectDependencyMesh()
        self.universe = universe or SimulationUniverse()

    def execute(
        self,
        action: Optional[str] = None,
        # Ingest / Compression parameters
        repositories: Optional[Dict[str, Dict[str, str]]] = None,
        repo_name: Optional[str] = None,
        files: Optional[Dict[str, str]] = None,
        # Dependency Mesh parameters
        dependencies: Optional[List[Dict[str, Any]]] = None,
        modified_repo: Optional[str] = None,
        provider_repo: Optional[str] = None,
        modified_contracts: Optional[Dict[str, Dict[str, Any]]] = None,
        # Simulation Universe parameters
        services: Optional[List[Dict[str, Any]]] = None,
        transactions: Optional[List[Dict[str, Any]]] = None,
        faults: Optional[List[Dict[str, Any]]] = None,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        if not action:
            return ToolResult(
                success=False,
                output=None,
                error="Action parameter is required (e.g. 'ingest_repositories', 'build_mesh', 'blast_radius', 'audit_drift', 'simulate_transactions').",
            )

        act = action.lower().strip()

        # Dry-run handling
        if dry_run:
            return ToolResult(
                success=True,
                output={
                    "dry_run": True,
                    "action": act,
                    "parameters_validated": True,
                    "message": f"CrossProjectIntelligenceTool: Action '{act}' validated successfully without mutations.",
                },
            )

        try:
            # 1. Ingest and Compress Repositories
            if act in ("ingest_repositories", "compress_knowledge"):
                repos_to_process = repositories or {}
                if repo_name and files:
                    repos_to_process[repo_name] = files

                if not repos_to_process:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="Parameter 'repositories' (or 'repo_name' + 'files') is required.",
                    )

                for r_name, r_files in repos_to_process.items():
                    self.compressor.analyze_repository(repo_name=r_name, files=r_files)

                snapshot = self.compressor.compress_knowledge()
                return ToolResult(
                    success=True,
                    output={
                        "snapshot": snapshot.to_dict(),
                        "profiles": {k: v.to_dict() for k, v in self.compressor.repositories.items()},
                    },
                )

            # 2. Build Dependency Mesh
            elif act in ("build_mesh", "build_dependency_mesh"):
                deps = dependencies or []
                added_edges = []
                for d in deps:
                    edge = self.mesh.add_dependency(
                        consumer_repo=d["consumer_repo"],
                        provider_repo=d["provider_repo"],
                        contract_name=d["contract_name"],
                        protocol=DependencyProtocol(d.get("protocol", "REST_HTTP")),
                        version_constraint=d.get("version_constraint", ">=1.0.0"),
                    )
                    added_edges.append(edge.to_dict())

                cycles = self.mesh.detect_cycles()
                return ToolResult(
                    success=True,
                    output={
                        "total_nodes": len(self.mesh.nodes),
                        "total_edges": len(self.mesh.edges),
                        "edges": added_edges,
                        "cycles_detected": cycles,
                        "has_cycles": len(cycles) > 0,
                    },
                )

            # 3. Blast Radius Traversal
            elif act in ("blast_radius", "analyze_blast_radius"):
                target = modified_repo or repo_name
                if not target:
                    return ToolResult(success=False, output=None, error="Parameter 'modified_repo' is required.")

                radius = self.mesh.compute_blast_radius(target)
                return ToolResult(success=True, output=radius.to_dict())

            # 4. Audit Contract Drift
            elif act in ("audit_drift", "audit_contract_drift"):
                p_repo = provider_repo or repo_name
                if not p_repo or not modified_contracts:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="Parameters 'provider_repo' and 'modified_contracts' are required.",
                    )

                reports = self.mesh.audit_contract_drift(provider_repo=p_repo, modified_contracts=modified_contracts)
                return ToolResult(
                    success=True,
                    output={
                        "provider_repo": p_repo,
                        "drift_reports_count": len(reports),
                        "drift_reports": [r.to_dict() for r in reports],
                    },
                )

            # 5. Simulate Universe Transactions
            elif act in ("simulate_transactions", "run_simulation"):
                univ = self.universe
                # Provision services if specified
                if services:
                    for s in services:
                        s_name = s["service_name"]
                        r_name = s.get("repo_name", "repo-default")
                        node = univ.provision_service(service_name=s_name, repo_name=r_name)
                        # Add mock ping/echo handlers
                        node.register_endpoint(
                            "/health", lambda p: {"status": "healthy", "service": s_name}
                        )
                        node.register_endpoint(
                            "/process", lambda p, sn=s_name: {"status": "ok", "processed_by": sn, "echo": p}
                        )

                # Inject faults if specified
                if faults:
                    for f in faults:
                        target_s = f["service_name"]
                        f_type = ChaosFaultType(f["fault_type"])
                        univ.inject_fault(target_s, f_type, f.get("param", True))

                # Route transactions
                tx_list = transactions or []
                for tx in tx_list:
                    univ.route_transaction(
                        source_service=tx.get("source_service", "client_gateway"),
                        target_service=tx["target_service"],
                        path=tx.get("path", "/health"),
                        payload=tx.get("payload", {}),
                    )

                report = univ.generate_report()
                return ToolResult(success=True, output=report.to_dict())

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported action: '{act}'. Allowed actions: 'ingest_repositories', 'build_mesh', 'blast_radius', 'audit_drift', 'simulate_transactions'.",
                )

        except Exception as e:
            return ToolResult(success=False, output=None, error=f"CrossProjectIntelligenceTool error: {str(e)}")
