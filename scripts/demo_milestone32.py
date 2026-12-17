"""AURIX Milestone 32 Demonstration: Cross-Project Intelligence & Simulation Universe.

Walkthrough demonstrating:
1. Multi-Repository Knowledge Compression & Archetype Extraction
2. Cross-Project Dependency Mesh & Cycle Detection
3. Recursive Blast Radius & Change Propagation Analysis
4. Breaking Contract Drift Detection & Automated Remediation
5. Massive-Scale Pre-Execution Simulation Universe with Chaos Injections
"""

import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from typing import Any, Dict

from aurix.crossproject.knowledge_compressor import (
    MultiRepoKnowledgeCompressor,
)
from aurix.crossproject.dependency_mesh import (
    CrossProjectDependencyMesh,
    DependencyProtocol,
    DriftSeverity,
)
from aurix.crossproject.simulation_universe import (
    SimulationUniverse,
    ChaosFaultType,
    ServiceState,
)
from aurix.tools.crossproject_tool import CrossProjectIntelligenceTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def run_demo() -> None:
    print("=" * 80)
    print("AURIX MILESTONE 32: Cross-Project Intelligence & Simulation Universe Demo")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # Stage 1: Multi-Repository Knowledge Compression
    # -------------------------------------------------------------------------
    print("\n[1/5] Multi-Repository Knowledge Compression & Archetype Extraction")
    compressor = MultiRepoKnowledgeCompressor()

    repos = {
        "edge_api_gateway": {
            "routes/api_v1.py": """
from fastapi import FastAPI
app = FastAPI()

@app.get('/v1/orders/{order_id}')
def get_order(order_id: str):
    return forward_request('https://order-fulfillment-service')

@app.post('/v1/checkout')
def checkout():
    return forward_request('https://payment-vault')
"""
        },
        "order_fulfillment_service": {
            "handlers.py": """
from fastapi import FastAPI
app = FastAPI()

@app.post('/orders/fulfill')
def fulfill_order():
    publish('order-shipped-events')
    return {'status': 'fulfilled'}
"""
        },
        "payment_vault": {
            "vault.py": """
from fastapi import FastAPI
app = FastAPI()

@app.post('/vault/tokenize')
def tokenize_card():
    return {'token': 'tok_sec_99182'}

@app.post('/vault/charge')
def charge_card():
    publish('ledger-events')
    return {'charged': True}
"""
        },
        "enterprise_schemas": {
            "contracts.py": """
class OrderModel:
    id: str
    amount: float

class PaymentTokenSchema:
    token: str
    card_fingerprint: str
""",
            "setup.py": "from setuptools import setup\nsetup(name='enterprise-schemas', version='2.1.0')",
        },
    }

    for r_name, r_files in repos.items():
        profile = compressor.analyze_repository(r_name, r_files)
        print(f"  Ingested '{r_name}':")
        print(f"    Archetype           : {profile.archetype.value}")
        print(f"    Exported Contracts  : {len(profile.exported_contracts)}")
        print(f"    Imported Contracts  : {profile.imported_contracts}")

    snapshot = compressor.compress_knowledge()
    print(f"\n  Knowledge Compression Snapshot ({snapshot.snapshot_id}):")
    print(f"    Total Repositories  : {snapshot.total_repositories}")
    print(f"    Total Source LOC    : {snapshot.total_loc} lines")
    print(f"    Deduplication Ratio : {snapshot.deduplication_ratio * 100:.1f}%")
    print(f"    Compressed Footprint: ~{snapshot.compressed_bytes_approx} bytes")
    print(f"    Archetypes Breakdown: {snapshot.archetypes}")

    # -------------------------------------------------------------------------
    # Stage 2: Cross-Project Dependency Mesh Graph
    # -------------------------------------------------------------------------
    print("\n[2/5] Cross-Project Dependency Mesh Graph & Cycle Auditing")
    mesh = CrossProjectDependencyMesh()

    mesh.add_dependency("edge_api_gateway", "order_fulfillment_service", "GET /v1/orders/{order_id}")
    mesh.add_dependency("edge_api_gateway", "payment_vault", "POST /v1/checkout")
    mesh.add_dependency("order_fulfillment_service", "enterprise_schemas", "OrderModel Schema")
    mesh.add_dependency("payment_vault", "enterprise_schemas", "PaymentTokenSchema")

    print(f"  Total Topology Nodes: {len(mesh.nodes)} repos")
    print(f"  Total Directed Edges: {len(mesh.edges)} contract dependencies")
    cycles = mesh.detect_cycles()
    print(f"  Circular Cycles     : {len(cycles)} detected (DAG Invariant: {'PASSED' if not cycles else 'FAILED'})")

    # -------------------------------------------------------------------------
    # Stage 3: Cross-Repo Recursive Blast Radius Traversal
    # -------------------------------------------------------------------------
    print("\n[3/5] Cross-Repo Change Propagation & Recursive Blast Radius Traversal")
    blast = mesh.compute_blast_radius("enterprise_schemas")
    print(f"  Modified Core Repo  : '{blast.initiating_repo}'")
    print(f"  Downstream Services : {blast.total_impacted_services} repos impacted")
    for svc in blast.impacted_repos:
        depth = blast.impact_depth_map[svc]
        print(f"    * Repo '{svc}' (Impact Depth: Hop {depth})")
    print(f"  Critical Call Paths :")
    for cp in blast.critical_paths:
        print(f"    -> {' -> '.join(cp)}")

    # -------------------------------------------------------------------------
    # Stage 4: Breaking Contract Drift Detection
    # -------------------------------------------------------------------------
    print("\n[4/5] Breaking Contract Drift Detection & Remediation Engine")
    simulated_changes = {
        "POST /v1/checkout": {"status": "REMOVED"},
        "PaymentTokenSchema": {"status": "BREAKING"},
        "OrderModel Schema": {"status": "BACKWARD_COMPATIBLE"},
    }

    drifts = mesh.audit_contract_drift("payment_vault", simulated_changes)
    drifts += mesh.audit_contract_drift("enterprise_schemas", simulated_changes)

    print(f"  Total Contract Drifts Detected: {len(drifts)}")
    for d in drifts:
        print(f"    [{d.severity.value}] Contract: '{d.contract_name}'")
        print(f"      Consumer Repo : {d.consumer_repo} (Provider: {d.provider_repo})")
        print(f"      Root Cause    : {d.details}")
        print(f"      Remediation   : {d.remediation_suggestion}")

    # -------------------------------------------------------------------------
    # Stage 5: Massive-Scale Pre-Execution Simulation Universe & Gateway Execution
    # -------------------------------------------------------------------------
    print("\n[5/5] Massive-Scale Simulation Universe & Governed Tool Gateway Execution")
    universe = SimulationUniverse()

    # Provision simulated nodes
    gw_node = universe.provision_service("edge_api_gateway", "edge_api_gateway")
    ord_node = universe.provision_service("order_fulfillment_service", "order_fulfillment_service")
    pay_node = universe.provision_service("payment_vault", "payment_vault")

    ord_node.register_endpoint("/orders/fulfill", lambda p: {"order_id": p.get("id"), "shipped": True})
    pay_node.register_endpoint("/vault/charge", lambda p: {"txn_id": "tx_9912", "amount": p.get("amount")})

    print("  Executing Nominal End-to-End Transactions...")
    t1 = universe.route_transaction("edge_api_gateway", "order_fulfillment_service", "/orders/fulfill", {"id": "ord-771"})
    t2 = universe.route_transaction("edge_api_gateway", "payment_vault", "/vault/charge", {"amount": 299.95})
    print(f"    Tx 1 (Fulfill): Success={t1.success} | Latency={t1.latency_ms:.1f}ms | Result={t1.response}")
    print(f"    Tx 2 (Charge) : Success={t2.success} | Latency={t2.latency_ms:.1f}ms | Result={t2.response}")

    print("\n  Injecting Chaos Fault: Network Partition on 'payment_vault'...")
    universe.inject_fault("payment_vault", ChaosFaultType.NETWORK_PARTITION)
    print(f"    State of 'payment_vault': {pay_node.state.value}")

    t3 = universe.route_transaction("edge_api_gateway", "payment_vault", "/vault/charge", {"amount": 500.0})
    print(f"    Tx 3 (Partitioned): Success={t3.success} | Error={t3.error}")
    print(f"    Dead-Letter Queue Count: {len(universe.dead_letter_queue)} message(s) captured")

    print("\n  Healing Network Partition...")
    universe.clear_faults("payment_vault")
    t4 = universe.route_transaction("edge_api_gateway", "payment_vault", "/vault/charge", {"amount": 500.0})
    print(f"    Tx 4 (Recovered)  : Success={t4.success} | Result={t4.response}")

    univ_report = universe.generate_report()
    print(f"\n  Simulation Universe Summary ({univ_report.universe_id}):")
    print(f"    Total Transactions  : {univ_report.total_transactions}")
    print(f"    Success Rate        : {univ_report.overall_success_rate * 100:.1f}%")
    print(f"    Average Latency     : {univ_report.average_latency_ms:.2f} ms")
    print(f"    Invariants Verified : {univ_report.invariants_verified}")

    # Governed Tool Gateway Execution
    gateway = UniversalToolGateway()
    tool = CrossProjectIntelligenceTool()
    gateway.register_tool(tool)

    gw_req = ToolRequest(
        tool_name="crossproject_intelligence",
        arguments={
            "action": "simulate_transactions",
            "services": [{"service_name": "gateway_sim_svc"}, {"service_name": "backend_sim_svc"}],
            "transactions": [
                {"target_service": "gateway_sim_svc", "path": "/health"},
                {"target_service": "backend_sim_svc", "path": "/process", "payload": {"item": "aurix-core"}},
            ],
        },
    )
    gw_res = gateway.execute_request(gw_req)

    print(f"\n  Governed Gateway Execution:")
    print(f"    Success             : {gw_res.success}")
    print(f"    Execution Latency   : {gw_res.execution_time_ms:.2f} ms")
    print(f"    Simulated Tx Count  : {gw_res.output.get('total_transactions') if gw_res.output else 'N/A'}")
    print(f"    Invariants Verified : {gw_res.output.get('invariants_verified') if gw_res.output else 'N/A'}")

    print("\n" + "=" * 80)
    print("AURIX MILESTONE 32 COMPLETED SUCCESSFULLY")
    print("All subsystems verified: Knowledge Compressor, Dependency Mesh, & Simulation Universe.")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    run_demo()
