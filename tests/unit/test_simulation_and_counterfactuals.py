"""Unit tests for Aurix Simulation & Digital Environments (Milestone 12).

Validates DigitalTwinEnvironment, CounterfactualSimulator, FailureLaboratory,
SyntheticDataGenerator, and SimulationTool.
"""

import pytest
from aurix.simulation.digital_twin import (
    DigitalTwinEnvironment,
    TwinService,
    ServiceHealth,
)
from aurix.simulation.counterfactual import (
    CounterfactualSimulator,
    ProposedActionType,
    CounterfactualOutcome,
)
from aurix.simulation.failure_laboratory import (
    FailureLaboratory,
    FaultType,
    FaultInjectionSpec,
    ChaosExperimentResult,
)
from aurix.simulation.synthetic_data import SyntheticDataGenerator
from aurix.tools.simulation_tool import SimulationTool


class TestDigitalTwinEnvironment:
    """Tests for Digital Twin modeling, snapshotting, and branching."""

    def test_register_and_query_services(self):
        twin = DigitalTwinEnvironment(name="test-env")
        svc1 = TwinService(
            service_id="auth-svc",
            name="Authentication Microservice",
            version="v1.2.0",
            replicas=3,
        )
        svc2 = TwinService(
            service_id="api-gw",
            name="Edge API Gateway",
            version="v2.0.0",
            dependencies=["auth-svc"],
        )
        twin.register_service(svc1)
        twin.register_service(svc2)

        summary = twin.get_topology_summary()
        assert summary["total_services"] == 2
        assert summary["health_distribution"]["HEALTHY"] == 2

    def test_forking_isolation(self):
        parent = DigitalTwinEnvironment()
        parent.register_service(TwinService(service_id="db", name="Postgres", version="15.1"))

        # Fork branch
        child = parent.fork(branch_name="experimental-feature")
        child_svc = child.get_service("db")
        assert child_svc is not None
        child_svc.version = "16.0-rc1"

        # Parent remains unaffected
        assert parent.get_service("db").version == "15.1"
        assert child.get_service("db").version == "16.0-rc1"

    def test_snapshot_and_restore(self):
        twin = DigitalTwinEnvironment()
        twin.register_service(TwinService(service_id="cache", name="Redis", version="7.0"))
        twin.set_config_flag("rate_limit_enabled", True)

        snap_name = twin.create_snapshot("pre-upgrade")
        # Mutate
        twin.get_service("cache").version = "7.2"
        twin.set_config_flag("rate_limit_enabled", False)

        # Restore
        ok = twin.restore_snapshot("pre-upgrade")
        assert ok is True
        assert twin.get_service("cache").version == "7.0"
        assert twin.config_flags["rate_limit_enabled"] is True


class TestCounterfactualSimulator:
    """Tests for What-If branching simulation and dependency cascade modeling."""

    def test_safe_scale_replicas_simulation(self):
        twin = DigitalTwinEnvironment()
        twin.register_service(TwinService(service_id="web", name="WebFrontend", replicas=2, latency_p95_ms=50.0))

        sim = CounterfactualSimulator(base_twin=twin)
        outcome = sim.simulate_action(
            scenario_name="scale-up",
            action_type=ProposedActionType.SCALE_REPLICAS,
            target_service_id="web",
            parameters={"replicas": 4},
        )

        assert outcome.safe_to_execute is True
        assert outcome.latency_delta_ms < 0  # Scaling up decreases latency
        assert len(outcome.cascading_failures) == 0

    def test_risky_upgrade_with_cascading_dependencies(self):
        twin = DigitalTwinEnvironment()
        # db is depended on by order-svc, which is depended on by gateway
        twin.register_service(TwinService(service_id="db-master", name="Database", version="v1.0"))
        twin.register_service(TwinService(service_id="order-svc", name="Orders", dependencies=["db-master"]))

        sim = CounterfactualSimulator(base_twin=twin)
        outcome = sim.simulate_action(
            scenario_name="db-breaking-migration",
            action_type=ProposedActionType.UPGRADE_VERSION,
            target_service_id="db-master",
            parameters={"version": "v2.0", "breaking_change": True},
        )

        assert outcome.safe_to_execute is False
        assert "order-svc" in outcome.blast_radius
        assert "order-svc" in outcome.cascading_failures


class TestFailureLaboratory:
    """Tests for Chaos Engineering and synthetic fault injection."""

    def test_latency_fault_injection(self):
        twin = DigitalTwinEnvironment()
        twin.register_service(TwinService(service_id="payment", name="PaymentService", latency_p95_ms=30.0))

        lab = FailureLaboratory()
        spec = FaultInjectionSpec(
            fault_id="f-lat",
            fault_type=FaultType.LATENCY_INJECTION,
            target_service_id="payment",
            intensity=0.8,
        )
        result = lab.inject_fault(spec, twin)
        assert result.survived is True
        assert result.resilience_score > 0.0

    def test_network_partition_with_replicas(self):
        twin = DigitalTwinEnvironment()
        # Service with redundancy (replicas=3)
        twin.register_service(TwinService(service_id="auth", name="Auth", replicas=3))

        lab = FailureLaboratory()
        spec = FaultInjectionSpec(
            fault_id="f-part",
            fault_type=FaultType.NETWORK_PARTITION,
            target_service_id="auth",
        )
        result = lab.inject_fault(spec, twin)
        assert result.survived is True  # Redundant replicas allowed survival
        assert result.resilience_score >= 0.8


class TestSyntheticDataGenerator:
    """Tests for synthetic stress data synthesis."""

    def test_data_generation(self):
        gen = SyntheticDataGenerator(seed=123)

        users = gen.generate_users(count=5)
        assert len(users) == 5
        assert "@" in users[0]["email"]

        txns = gen.generate_payment_transactions(count=10)
        assert len(txns) == 10
        assert txns[0]["amount"] > 0

        payloads = gen.generate_api_stress_payloads(count=6)
        assert len(payloads) == 6
        assert "total_usd" in payloads[0]["body"]


class TestSimulationTool:
    """Tests for SimulationTool UniversalToolGateway execution."""

    def test_tool_workflow(self):
        tool = SimulationTool()

        # 1. Register service
        reg_res = tool.execute(
            action="REGISTER_SERVICE",
            service_id="catalog-svc",
            service_name="Product Catalog",
            replicas=2,
        )
        assert reg_res.success is True

        # 2. Create snapshot
        snap_res = tool.execute(action="CREATE_SNAPSHOT", snapshot_name="initial-state")
        assert snap_res.success is True

        # 3. Simulate counterfactual action
        sim_res = tool.execute(
            action="SIMULATE_ACTION",
            scenario_name="catalog-scale",
            action_type="SCALE_REPLICAS",
            target_service_id="catalog-svc",
            parameters={"replicas": 4},
        )
        assert sim_res.success is True
        assert sim_res.output["safe_to_execute"] is True

        # 4. Inject fault
        fault_res = tool.execute(
            action="INJECT_FAULT",
            fault_type="LATENCY_INJECTION",
            target_service_id="catalog-svc",
            intensity=0.5,
        )
        assert fault_res.success is True
        assert fault_res.output["survived"] is True

        # 5. Synthetic data
        data_res = tool.execute(action="GENERATE_SYNTHETIC_DATA", data_type="USERS", count=3)
        assert data_res.success is True
        assert data_res.output["count"] == 3

        # 6. Audit resilience
        audit_res = tool.execute(action="RESILIENCE_AUDIT")
        assert audit_res.success is True
        assert audit_res.output["total_experiments"] >= 1

    def test_tool_dry_run(self):
        tool = SimulationTool()
        dry_res = tool.dry_run(action="GET_TOPOLOGY")
        assert dry_res.success is True
        assert dry_res.dry_run is True
