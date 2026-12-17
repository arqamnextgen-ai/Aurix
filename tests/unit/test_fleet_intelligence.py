"""Unit tests for Aurix 15-Device Fleet Intelligence & Mesh Orchestration (Milestone 16).

Validates DeviceEnrollmentManager, FleetMissionController, P2PMeshSync,
and FleetTool.
"""

import pytest
from aurix.fleet.enrollment import (
    DeviceEnrollmentManager,
    DeviceType,
    DeviceStatus,
    HardwareSpecs,
    FleetDevice,
)
from aurix.fleet.mission_controller import (
    FleetMissionController,
    WorkloadTask,
    WorkloadType,
    FleetMission,
)
from aurix.fleet.p2p_sync import (
    P2PMeshSync,
    MeshStateRecord,
)
from aurix.tools.fleet_tool import FleetTool


class TestDeviceEnrollment:
    """Tests for mTLS device onboarding, capacity bounds, and heartbeat tracking."""

    def test_enrollment_and_tls_fingerprint(self):
        mgr = DeviceEnrollmentManager(cluster_secret="test-secret")
        dev = mgr.enroll_device(
            hostname="laptop-dev-01",
            ip_address="192.168.1.101",
            device_type=DeviceType.LAPTOP_WORKSTATION,
            hardware=HardwareSpecs(cpu_cores=16, ram_gb=32.0, has_gpu=True, gpu_model="RTX 4090"),
            tls_cert_pem="-----BEGIN CERTIFICATE-----\nMIIB...\n-----END CERTIFICATE-----",
            auth_token="test-secret",
        )

        assert dev.device_id == "dev-node-01"
        assert dev.status == DeviceStatus.ACTIVE
        assert len(dev.tls_fingerprint) == 64  # SHA-256
        assert dev.hardware.has_gpu is True

    def test_invalid_auth_token_rejected(self):
        mgr = DeviceEnrollmentManager(cluster_secret="valid-secret")
        with pytest.raises(PermissionError):
            mgr.enroll_device(
                hostname="rogue-node",
                ip_address="10.0.0.99",
                device_type=DeviceType.LAPTOP_WORKSTATION,
                hardware=HardwareSpecs(),
                tls_cert_pem="cert",
                auth_token="wrong-token",
            )

    def test_15_device_capacity_limit(self):
        mgr = DeviceEnrollmentManager(cluster_secret="secret")
        # Enroll 15 devices up to capacity
        for i in range(15):
            mgr.enroll_device(
                hostname=f"laptop-{i+1:02d}",
                ip_address=f"192.168.1.{i+10}",
                device_type=DeviceType.LAPTOP_WORKSTATION,
                hardware=HardwareSpecs(),
                tls_cert_pem=f"cert-{i}",
                auth_token="secret",
            )
        assert len(mgr.list_devices()) == 15

        # Attempting to enroll 16th device must raise capacity error
        with pytest.raises(ValueError) as excinfo:
            mgr.enroll_device(
                hostname="laptop-16",
                ip_address="192.168.1.26",
                device_type=DeviceType.LAPTOP_WORKSTATION,
                hardware=HardwareSpecs(),
                tls_cert_pem="cert-16",
                auth_token="secret",
            )
        assert "maximum capacity of 15" in str(excinfo.value)


class TestFleetMissionController:
    """Tests for hardware-affinity distributed mission scheduling."""

    def test_hardware_affinity_scheduling(self):
        mgr = DeviceEnrollmentManager(cluster_secret="secret")
        # Node 1: Heavy GPU laptop
        n1 = mgr.enroll_device(
            hostname="laptop-gpu",
            ip_address="192.168.1.50",
            device_type=DeviceType.LAPTOP_WORKSTATION,
            hardware=HardwareSpecs(cpu_cores=8, ram_gb=32.0, has_gpu=True),
            tls_cert_pem="c1",
            auth_token="secret",
        )
        # Node 2: High core compile laptop
        n2 = mgr.enroll_device(
            hostname="laptop-compile",
            ip_address="192.168.1.51",
            device_type=DeviceType.LAPTOP_WORKSTATION,
            hardware=HardwareSpecs(cpu_cores=24, ram_gb=64.0, has_gpu=False),
            tls_cert_pem="c2",
            auth_token="secret",
        )

        controller = FleetMissionController(enrollment_mgr=mgr)
        tasks = [
            WorkloadTask(task_id="t-gpu", workload_type=WorkloadType.MODEL_INFERENCE_GPU, title="Local LLM inference", requires_gpu=True),
            WorkloadTask(task_id="t-compile", workload_type=WorkloadType.COMPILATION, title="C++ binary compilation", required_cores=16),
        ]
        mission = controller.create_mission(title="Build & Benchmark", tasks=tasks)
        dispatched = controller.dispatch_mission(mission.mission_id)

        assert dispatched.tasks[0].assigned_device_id == n1.device_id
        assert dispatched.tasks[1].assigned_device_id == n2.device_id

        # Complete task
        controller.complete_task(mission.mission_id, "t-gpu", "Inference took 42ms")
        assert controller.get_mission(mission.mission_id).progress_pct == 50.0

        controller.complete_task(mission.mission_id, "t-compile", "Build finished")
        assert controller.get_mission(mission.mission_id).status == "COMPLETED"
        assert controller.get_mission(mission.mission_id).progress_pct == 100.0


class TestP2PMeshSync:
    """Tests for distributed state replication and Lamport clock conflict resolution."""

    def test_p2p_gossip_and_clocks(self):
        node_a = P2PMeshSync(local_device_id="node-a")
        node_b = P2PMeshSync(local_device_id="node-b")

        # Node A sets state
        node_a.set_state("active_mission_id", "mission-101")
        assert node_a.lamport_clock == 1

        # Node A gossips to Node B
        gossip_payload = node_a.export_gossip_payload()
        merged = node_b.merge_remote_gossip(gossip_payload)

        assert merged == 1
        assert node_b.get_state("active_mission_id") == "mission-101"
        assert node_b.lamport_clock >= 2


class TestFleetTool:
    """Tests for FleetTool UniversalToolGateway execution."""

    def test_tool_workflow(self):
        tool = FleetTool()

        # 1. Enroll
        en_res = tool.execute(
            action="ENROLL_DEVICE",
            hostname="fleet-workstation-01",
            ip_address="192.168.1.200",
            tls_cert_pem="test-pem-data",
            auth_token="aurix-fleet-mesh-token-2026",
            cpu_cores=16,
            has_gpu=True,
        )
        assert en_res.success is True
        dev_id = en_res.output["device_id"]

        # 2. Heartbeat
        hb_res = tool.execute(action="HEARTBEAT", device_id=dev_id)
        assert hb_res.success is True

        # 3. List
        list_res = tool.execute(action="LIST_DEVICES")
        assert list_res.success is True
        assert list_res.output["total_devices"] == 1

        # 4. Dispatch mission
        m_res = tool.execute(
            action="DISPATCH_MISSION",
            title="Distributed Code Verification",
            tasks_data=[{"title": "Unit tests", "workload_type": "TEST_EXECUTION"}],
        )
        assert m_res.success is True
        assert m_res.output["status"] == "RUNNING"

        # 5. P2P state sync
        s_res = tool.execute(action="SYNC_STATE", state_key="mesh_topology", state_value={"status": "optimal"})
        assert s_res.success is True

        # 6. Mesh summary
        sum_res = tool.execute(action="GET_MESH_SUMMARY")
        assert sum_res.success is True
        assert sum_res.output["active_fleet_nodes"] == 1

    def test_tool_dry_run(self):
        tool = FleetTool()
        dry_res = tool.dry_run(action="LIST_DEVICES")
        assert dry_res.success is True
        assert dry_res.dry_run is True
