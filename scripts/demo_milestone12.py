"""Aurix Milestone 12 Demo: Simulation & Digital Environments.

Demonstrates:
1. Multi-tier infrastructure Digital Twin modeling & state snapshotting
2. Counterfactual "What-If" branching action simulation & dependency cascade analysis
3. Failure Laboratory chaos fault injection & system resilience audits
4. Synthetic high-volume stress data generation for database migrations
5. UniversalToolGateway governed execution boundary
"""

import sys
import os
import json

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.simulation.digital_twin import (
    DigitalTwinEnvironment,
    TwinService,
    ServiceHealth,
)
from aurix.simulation.counterfactual import (
    CounterfactualSimulator,
    ProposedActionType,
)
from aurix.simulation.failure_laboratory import (
    FailureLaboratory,
    FaultType,
    FaultInjectionSpec,
)
from aurix.simulation.synthetic_data import SyntheticDataGenerator
from aurix.tools.simulation_tool import SimulationTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def main():
    print("=" * 80)
    print(" AURIX M12: SIMULATION & DIGITAL ENVIRONMENTS DEMO")
    print("=" * 80)

    # 1. Initialize Multi-Tier Digital Twin Environment
    print("\n[Step 1] Constructing Multi-Tier Digital Twin Environment...")
    twin = DigitalTwinEnvironment(name="production-cluster-twin")

    services = [
        TwinService(service_id="db-master", name="PostgreSQL Primary", version="v15.2", replicas=1, latency_p95_ms=12.0),
        TwinService(service_id="payment-gw", name="Payment Gateway", version="v2.1", replicas=2, latency_p95_ms=45.0, dependencies=["db-master"]),
        TwinService(service_id="order-svc", name="Order Processing Engine", version="v3.0", replicas=3, latency_p95_ms=30.0, dependencies=["payment-gw", "db-master"]),
        TwinService(service_id="edge-api", name="Public API Gateway", version="v1.8", replicas=4, latency_p95_ms=18.0, dependencies=["order-svc"]),
    ]

    for svc in services:
        twin.register_service(svc)
        print(f" -> Registered Service: {svc.service_id:<12} (v{svc.version}, {svc.replicas} replicas, P95: {svc.latency_p95_ms}ms, Deps: {svc.dependencies})")

    # Checkpoint snapshot
    snap_id = twin.create_snapshot("clean-baseline-v1")
    print(f" -> Checkpoint Snapshot Created: '{snap_id}'")

    # 2. Counterfactual "What-If" Branching Simulation
    print("\n[Step 2] Evaluating Counterfactual 'What-If' Scenarios on Twin Forks...")
    cf_sim = CounterfactualSimulator(base_twin=twin)

    # Scenario 1: Safe horizontal scale
    print("\n -> [Scenario 1] What if we scale 'order-svc' from 3 to 6 replicas?")
    out1 = cf_sim.simulate_action(
        scenario_name="scale-order-service",
        action_type=ProposedActionType.SCALE_REPLICAS,
        target_service_id="order-svc",
        parameters={"replicas": 6},
    )
    print(f"    Safe to Execute: {out1.safe_to_execute} | Latency Delta: {out1.latency_delta_ms:+.1f}ms")
    print(f"    Recommendation:  {out1.recommendation}")

    # Scenario 2: High-risk database schema migration causing table lock
    print("\n -> [Scenario 2] What if we run an unindexed schema migration with 350ms lock on 'db-master'?")
    out2 = cf_sim.simulate_action(
        scenario_name="unindexed-db-migration",
        action_type=ProposedActionType.SCHEMA_MIGRATION,
        target_service_id="db-master",
        parameters={"lock_duration_ms": 350.0},
    )
    print(f"    Safe to Execute:    {out2.safe_to_execute} | Latency Delta: {out2.latency_delta_ms:+.1f}ms")
    print(f"    Blast Radius:       {out2.blast_radius}")
    print(f"    Cascading Failures: {out2.cascading_failures}")
    print(f"    Recommendation:     {out2.recommendation}")

    # Verify baseline is unaffected
    print(f"\n -> Baseline Digital Twin Status: db-master={twin.get_service('db-master').status.value} (Untouched)")

    # 3. Failure Laboratory & Chaos Fault Injection
    print("\n[Step 3] Executing Failure Laboratory Chaos Stress-Tests...")
    failure_lab = FailureLaboratory()

    # Injected Fault: High-latency network degradation
    spec_latency = FaultInjectionSpec(
        fault_id="flt-lat-01",
        fault_type=FaultType.LATENCY_INJECTION,
        target_service_id="payment-gw",
        intensity=0.7,
    )
    res_lat = failure_lab.inject_fault(spec_latency, twin)
    print(f" -> Fault [LATENCY]: Target={res_lat.fault_spec.target_service_id} | Survived={res_lat.survived} | Resilience Score={res_lat.resilience_score}")
    print(f"    Observations: {res_lat.observations}")

    # Injected Fault: Network partition on single-replica DB
    spec_part = FaultInjectionSpec(
        fault_id="flt-part-01",
        fault_type=FaultType.NETWORK_PARTITION,
        target_service_id="db-master",
    )
    res_part = failure_lab.inject_fault(spec_part, twin)
    print(f" -> Fault [PARTITION]: Target={res_part.fault_spec.target_service_id} | Survived={res_part.survived} | Resilience Score={res_part.resilience_score}")
    print(f"    Impacted Cascade: {res_part.impacted_services}")

    audit = failure_lab.get_resilience_audit()
    print(f"\n -> Overall Resilience Audit: Score={audit['overall_resilience_score']}, Survival Rate={audit['survival_rate']*100}%")

    # 4. Synthetic Stress Data Generator
    print("\n[Step 4] Synthesizing Domain Data for Database & API Migration Testing...")
    data_gen = SyntheticDataGenerator(seed=777)

    mock_users = data_gen.generate_users(count=3)
    print(f" -> Generated {len(mock_users)} Mock User Profiles:")
    for u in mock_users:
        print(f"    * {u['name']:<20} ({u['email']:<30}) [Role: {u['role']}]")

    mock_txns = data_gen.generate_payment_transactions(count=3)
    print(f"\n -> Generated {len(mock_txns)} Payment Ledger Transactions:")
    for t in mock_txns:
        print(f"    * {t['transaction_id']}: ${t['amount']} {t['currency']} [{t['status']}] (P95: {t['latency_recorded_ms']}ms)")

    # 5. Universal Tool Gateway Integration
    print("\n[Step 5] Universal Tool Gateway Governed Invocation...")
    gateway = UniversalToolGateway()
    sim_tool = SimulationTool(
        digital_twin=twin,
        counterfactual_sim=cf_sim,
        failure_lab=failure_lab,
        data_generator=data_gen,
    )
    gateway.register_tool(sim_tool)

    req = ToolRequest(
        tool_name="simulation",
        arguments={"action": "GET_TOPOLOGY"},
    )
    tool_res = gateway.execute_request(req)
    print(f" -> Tool Gateway Execution: Success={tool_res.success}, Time={tool_res.execution_time_ms}ms")
    print(f" -> Active Services in Twin: {tool_res.output['total_services']}")
    print(f" -> Health Breakdown: {tool_res.output['health_distribution']}")

    print("\n" + "=" * 80)
    print(" AURIX M12 SIMULATION & DIGITAL ENVIRONMENTS DEMO COMPLETED!")
    print("=" * 80)


if __name__ == "__main__":
    main()
