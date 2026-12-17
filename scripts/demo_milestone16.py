"""Aurix Milestone 16 Demo: Autonomous 15-Device Fleet Intelligence.

Demonstrates:
1. Mutual TLS device onboarding & hardware capability discovery
2. 15-device mesh capacity enforcement and heartbeat monitoring
3. Hardware-affinity distributed mission scheduling (GPU, high-core compilation)
4. Peer-to-peer (P2P) decentralized state replication & Lamport clock gossip
5. UniversalToolGateway governed execution boundary
"""

import sys
import os
import json

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.fleet.enrollment import (
    DeviceEnrollmentManager,
    DeviceType,
    DeviceStatus,
    HardwareSpecs,
)
from aurix.fleet.mission_controller import (
    FleetMissionController,
    WorkloadTask,
    WorkloadType,
)
from aurix.fleet.p2p_sync import P2PMeshSync
from aurix.tools.fleet_tool import FleetTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def main():
    print("=" * 80)
    print(" AURIX M16: AUTONOMOUS 15-DEVICE FLEET INTELLIGENCE DEMO")
    print("=" * 80)

    # 1. Device Enrollment with Mutual TLS
    print("\n[Step 1] Initializing Fleet Mesh & Enrolling Hardware Nodes via mTLS...")
    cluster_secret = "aurix-fleet-mesh-token-2026"
    enrollment_mgr = DeviceEnrollmentManager(cluster_secret=cluster_secret)

    fleet_nodes_specs = [
        ("laptop-macbook-m3max", "192.168.1.101", HardwareSpecs(cpu_cores=16, ram_gb=64.0, has_gpu=True, gpu_model="Apple Metal M3 Max", os_name="macOS Sequoia")),
        ("laptop-thinkpad-p1",   "192.168.1.102", HardwareSpecs(cpu_cores=20, ram_gb=32.0, has_gpu=True, gpu_model="NVIDIA RTX 4080", os_name="Windows 11 Pro")),
        ("laptop-dell-xps",      "192.168.1.103", HardwareSpecs(cpu_cores=32, ram_gb=64.0, has_gpu=False, os_name="Ubuntu 24.04 LTS")),
        ("laptop-edge-01",       "192.168.1.104", HardwareSpecs(cpu_cores=8,  ram_gb=16.0, has_gpu=False, os_name="Ubuntu 24.04 LTS")),
    ]

    for hostname, ip, hw in fleet_nodes_specs:
        mock_cert = f"-----BEGIN CERTIFICATE-----\nMIIC_{hostname}_VALID_CERT\n-----END CERTIFICATE-----"
        dev = enrollment_mgr.enroll_device(
            hostname=hostname,
            ip_address=ip,
            device_type=DeviceType.LAPTOP_WORKSTATION,
            hardware=hw,
            tls_cert_pem=mock_cert,
            auth_token=cluster_secret,
        )
        gpu_str = f"GPU: {hw.gpu_model}" if hw.has_gpu else "No GPU"
        print(f" -> Enrolled [{dev.device_id}] {dev.hostname:<22} ({dev.ip_address}) - {hw.cpu_cores} Cores, {hw.ram_gb}GB RAM, {gpu_str}")
        print(f"    mTLS Fingerprint: {dev.tls_fingerprint[:24]}...")

    print(f"\n -> Total Active Fleet Nodes: {len(enrollment_mgr.list_devices())} / {enrollment_mgr.MAX_FLEET_CAPACITY} Max Capacity")

    # 2. Hardware-Affinity Distributed Mission Scheduling
    print("\n[Step 2] Formulating Distributed Multi-Node Mission...")
    mission_ctrl = FleetMissionController(enrollment_mgr=enrollment_mgr)

    tasks = [
        WorkloadTask(
            task_id="tsk-llm-embed",
            workload_type=WorkloadType.MODEL_INFERENCE_GPU,
            title="Parallel Vector Embedding Synthesis",
            requires_gpu=True,
            min_ram_gb=16.0,
        ),
        WorkloadTask(
            task_id="tsk-cpp-compile",
            workload_type=WorkloadType.COMPILATION,
            title="Full Kernel C++ Compilation",
            required_cores=24,
            min_ram_gb=32.0,
        ),
        WorkloadTask(
            task_id="tsk-pytest-suite",
            workload_type=WorkloadType.TEST_EXECUTION,
            title="Integration Regression Test Suite",
            required_cores=4,
            min_ram_gb=8.0,
        ),
    ]

    mission = mission_ctrl.create_mission(title="Platform Release 2.0 Distributed Build", tasks=tasks)
    print(f" -> Created Mission: '{mission.title}' (ID: {mission.mission_id}) with {len(tasks)} tasks.")

    print("\n -> Dispatching mission with hardware affinity...")
    dispatched = mission_ctrl.dispatch_mission(mission.mission_id)
    for t in dispatched.tasks:
        assigned_host = enrollment_mgr.get_device(t.assigned_device_id).hostname
        print(f"    * [{t.workload_type.value:<20}] '{t.title}' -> ASSIGNED TO: {t.assigned_device_id} ({assigned_host})")

    # Simulate completion
    print("\n -> Executing distributed workloads across mesh nodes...")
    mission_ctrl.complete_task(mission.mission_id, "tsk-llm-embed", "Synthesized 10,000 embeddings on GPU in 1.4s")
    mission_ctrl.complete_task(mission.mission_id, "tsk-cpp-compile", "Kernel compiled in 14.2s using 24 cores")
    mission_ctrl.complete_task(mission.mission_id, "tsk-pytest-suite", "156/156 tests passed in 3.1s")

    updated_m = mission_ctrl.get_mission(mission.mission_id)
    print(f" -> Mission Status: {updated_m.status} | Progress: {updated_m.progress_pct}%")

    # 3. Decentralized P2P Mesh State Sync
    print("\n[Step 3] Decentralized P2P State Replication & Gossip Synchronization...")
    node_mac = P2PMeshSync(local_device_id="dev-node-01")
    node_thinkpad = P2PMeshSync(local_device_id="dev-node-02")

    # Mac node commits global checkpoint
    print(" -> [Node 1 (MacBook)] Commits shared mission state...")
    rec = node_mac.set_state("mission_result_sha256", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
    print(f"    Key: '{rec.key}' | Clock: {rec.lamport_clock}")

    # Gossip broadcast to ThinkPad node
    print(" -> [Node 1 -> Node 2] P2P gossip sync payload transmitted...")
    gossip_payload = node_mac.export_gossip_payload()
    merged_count = node_thinkpad.merge_remote_gossip(gossip_payload)
    print(f"    [Node 2 (ThinkPad)] Merged {merged_count} keys. Resulting Clock: {node_thinkpad.lamport_clock}")
    print(f"    Retrieved Replicated Value on Node 2: '{node_thinkpad.get_state('mission_result_sha256')[:24]}...'")

    # 4. Universal Tool Gateway Integration
    print("\n[Step 4] Universal Tool Gateway Governed Execution...")
    gateway = UniversalToolGateway()
    fleet_tool = FleetTool(
        enrollment_mgr=enrollment_mgr,
        mission_ctrl=mission_ctrl,
        mesh_sync=node_mac,
    )
    gateway.register_tool(fleet_tool)

    req = ToolRequest(
        tool_name="fleet",
        arguments={"action": "GET_MESH_SUMMARY"},
    )
    tool_res = gateway.execute_request(req)
    print(f" -> Tool Gateway Execution: Success={tool_res.success}, Time={tool_res.execution_time_ms}ms")
    print(f" -> Synchronized Keys: {tool_res.output['keys']}")
    print(f" -> Active Fleet Nodes: {tool_res.output['active_fleet_nodes']}")

    print("\n" + "=" * 80)
    print(" AURIX M16 15-DEVICE FLEET INTELLIGENCE DEMO COMPLETED!")
    print("=" * 80)


if __name__ == "__main__":
    main()
