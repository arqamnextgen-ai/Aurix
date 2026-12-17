"""Unit tests for Milestone 32: Cross-Project Intelligence & Simulation Universe."""

import pytest
from typing import Any, Dict

from aurix.crossproject.knowledge_compressor import (
    ArchetypePattern,
    MultiRepoKnowledgeCompressor,
)
from aurix.crossproject.dependency_mesh import (
    CrossProjectDependencyMesh,
    DependencyProtocol,
    DriftSeverity,
)
from aurix.crossproject.simulation_universe import (
    ChaosFaultType,
    ServiceState,
    SimulationUniverse,
)
from aurix.tools.crossproject_tool import CrossProjectIntelligenceTool


class TestCrossProjectAndSimulationUniverse:
    """Test suite verifying multi-repo compression, dependency mesh, and virtual universe execution."""

    def test_multi_repo_knowledge_compression(self) -> None:
        compressor = MultiRepoKnowledgeCompressor()

        gateway_files = {
            "routes.py": """
from fastapi import FastAPI
app = FastAPI()

@app.get('/api/v1/users')
def get_users():
    return forward_request('https://user-service')

@app.post('/api/v1/payments')
def process_payment():
    return forward_request('https://billing-service')
"""
        }

        service_files = {
            "app.py": """
from fastapi import FastAPI
app = FastAPI()

@app.get('/health')
def health():
    return {'status': 'healthy'}

@app.post('/charge')
def charge():
    publish('payment-events')
    return {'charged': True}
"""
        }

        proto_files = {
            "models.py": """
class UserModel:
    id: int
    name: str

class PaymentEventSchema:
    event_id: str
    amount: float
""",
            "setup.py": "from setuptools import setup\nsetup(name='shared-models')",
        }

        p1 = compressor.analyze_repository("api_gateway_repo", gateway_files)
        p2 = compressor.analyze_repository("billing_service_repo", service_files)
        p3 = compressor.analyze_repository("shared_contracts_repo", proto_files)

        assert p1.archetype in (ArchetypePattern.API_GATEWAY, ArchetypePattern.REST_MICROSERVICE)
        assert p2.archetype in (ArchetypePattern.EVENT_DRIVEN_WORKER, ArchetypePattern.REST_MICROSERVICE)
        assert p3.archetype == ArchetypePattern.SHARED_CONTRACT_LIBRARY

        snapshot = compressor.compress_knowledge()
        assert snapshot.total_repositories == 3
        assert snapshot.total_loc > 0
        assert snapshot.shared_interfaces_count >= 2
        assert snapshot.deduplication_ratio > 0.0
        assert "api_gateway_repo" in snapshot.common_contract_index.get("REST_SERVICE:user-service", [None])[0]

    def test_dependency_mesh_and_cycle_detection(self) -> None:
        mesh = CrossProjectDependencyMesh()

        # Build clean DAG
        mesh.add_dependency("web_frontend", "api_gateway", "GET /api/v1/data")
        mesh.add_dependency("api_gateway", "auth_service", "POST /auth/token")
        mesh.add_dependency("api_gateway", "order_service", "POST /orders")
        mesh.add_dependency("order_service", "inventory_service", "POST /inventory/reserve")

        assert len(mesh.nodes) == 5
        assert len(mesh.edges) == 4
        assert mesh.detect_cycles() == []

        # Add circular dependency: inventory_service -> api_gateway
        mesh.add_dependency("inventory_service", "api_gateway", "POST /events/notify")
        cycles = mesh.detect_cycles()
        assert len(cycles) > 0
        # Cycle contains the loop
        flat_cycle = [node for cycle in cycles for node in cycle]
        assert "api_gateway" in flat_cycle
        assert "order_service" in flat_cycle
        assert "inventory_service" in flat_cycle

    def test_cross_repo_blast_radius(self) -> None:
        mesh = CrossProjectDependencyMesh()

        # Core base library -> Services -> Gateway
        mesh.add_dependency("billing_svc", "shared_kernel", "shared_lib")
        mesh.add_dependency("auth_svc", "shared_kernel", "shared_lib")
        mesh.add_dependency("api_gw", "billing_svc", "POST /charge")
        mesh.add_dependency("web_ui", "api_gw", "POST /checkout")

        radius = mesh.compute_blast_radius("shared_kernel")

        assert radius.initiating_repo == "shared_kernel"
        assert "billing_svc" in radius.impacted_repos
        assert "auth_svc" in radius.impacted_repos
        assert "api_gw" in radius.impacted_repos
        assert "web_ui" in radius.impacted_repos
        assert radius.total_impacted_services == 4
        # Verify depth
        assert radius.impact_depth_map["billing_svc"] == 1
        assert radius.impact_depth_map["auth_svc"] == 1
        assert radius.impact_depth_map["api_gw"] == 2
        assert radius.impact_depth_map["web_ui"] == 3

    def test_contract_drift_detection(self) -> None:
        mesh = CrossProjectDependencyMesh()
        mesh.add_dependency("checkout_app", "payment_gw", "POST /v1/charge")

        # 1. Critical removed contract
        drift_critical = mesh.audit_contract_drift(
            provider_repo="payment_gw",
            modified_contracts={"POST /v1/charge": {"status": "REMOVED"}},
        )
        assert len(drift_critical) == 1
        assert drift_critical[0].severity == DriftSeverity.CRITICAL_OUTAGE
        assert "checkout_app" == drift_critical[0].consumer_repo

        # 2. Breaking schema change
        drift_breaking = mesh.audit_contract_drift(
            provider_repo="payment_gw",
            modified_contracts={"POST /v1/charge": {"status": "BREAKING"}},
        )
        assert len(drift_breaking) == 1
        assert drift_breaking[0].severity == DriftSeverity.BREAKING

        # 3. Non-breaking backward compatible change
        drift_safe = mesh.audit_contract_drift(
            provider_repo="payment_gw",
            modified_contracts={"POST /v1/charge": {"status": "BACKWARD_COMPATIBLE"}},
        )
        assert len(drift_safe) == 1
        assert drift_safe[0].severity == DriftSeverity.NON_BREAKING

    def test_simulation_universe_nominal_and_fault_injection(self) -> None:
        univ = SimulationUniverse()

        # Provision virtual microservices
        auth = univ.provision_service("auth_svc", "repo-auth")
        auth.register_endpoint("/verify", lambda p: {"authorized": p.get("token") == "valid_sec_tok"})

        orders = univ.provision_service("order_svc", "repo-orders")
        orders.register_endpoint("/create", lambda p: {"order_id": 901, "item": p.get("item")})

        # Test nominal transactions
        tr1 = univ.route_transaction("gateway", "auth_svc", "/verify", {"token": "valid_sec_tok"})
        assert tr1.success is True
        assert tr1.response == {"authorized": True}

        tr2 = univ.route_transaction("gateway", "order_svc", "/create", {"item": "keyboard"})
        assert tr2.success is True
        assert tr2.response == {"order_id": 901, "item": "keyboard"}

        # Inject Chaos Fault: Network partition on auth_svc
        univ.inject_fault("auth_svc", ChaosFaultType.NETWORK_PARTITION)
        assert auth.state == ServiceState.PARTITIONED

        tr3 = univ.route_transaction("gateway", "auth_svc", "/verify", {"token": "valid_sec_tok"})
        assert tr3.success is False
        assert "Network partition" in tr3.error
        assert len(univ.dead_letter_queue) == 1

        # Generate universe health report
        rep = univ.generate_report()
        assert rep.total_transactions == 3
        assert rep.successful_transactions == 2
        assert rep.failed_transactions == 1
        assert rep.invariants_verified is True

        # Clear fault
        univ.clear_faults("auth_svc")
        assert auth.state == ServiceState.HEALTHY
        tr4 = univ.route_transaction("gateway", "auth_svc", "/verify", {"token": "valid_sec_tok"})
        assert tr4.success is True

    def test_crossproject_tool_gateway(self) -> None:
        tool = CrossProjectIntelligenceTool()

        # 1. Dry run
        dry = tool.execute(action="ingest_repositories", dry_run=True)
        assert dry.success is True
        assert dry.output["dry_run"] is True

        # 2. Ingest Repositories via gateway
        ingest_res = tool.execute(
            action="ingest_repositories",
            repositories={
                "repo_alpha": {"server.py": "@app.get('/items')\ndef items(): pass"},
                "repo_beta": {"client.py": "fetch('http://repo_alpha')"},
            },
        )
        assert ingest_res.success is True
        assert ingest_res.output["snapshot"]["total_repositories"] == 2

        # 3. Build Mesh via gateway
        mesh_res = tool.execute(
            action="build_mesh",
            dependencies=[
                {"consumer_repo": "service_a", "provider_repo": "service_b", "contract_name": "API_V1"},
                {"consumer_repo": "service_b", "provider_repo": "service_c", "contract_name": "DB_CONN"},
            ],
        )
        assert mesh_res.success is True
        assert mesh_res.output["total_nodes"] == 3
        assert mesh_res.output["has_cycles"] is False

        # 4. Blast Radius via gateway
        blast_res = tool.execute(action="blast_radius", modified_repo="service_c")
        assert blast_res.success is True
        assert "service_b" in blast_res.output["impacted_repos"]
        assert "service_a" in blast_res.output["impacted_repos"]

        # 5. Audit Drift via gateway
        drift_res = tool.execute(
            action="audit_drift",
            provider_repo="service_b",
            modified_contracts={"API_V1": {"status": "BREAKING"}},
        )
        assert drift_res.success is True
        assert drift_res.output["drift_reports_count"] == 1
        assert drift_res.output["drift_reports"][0]["severity"] == "BREAKING"

        # 6. Simulate Transactions via gateway
        sim_res = tool.execute(
            action="simulate_transactions",
            services=[{"service_name": "auth_node"}, {"service_name": "data_node"}],
            transactions=[{"target_service": "auth_node", "path": "/health"}],
        )
        assert sim_res.success is True
        assert sim_res.output["successful_transactions"] == 1
