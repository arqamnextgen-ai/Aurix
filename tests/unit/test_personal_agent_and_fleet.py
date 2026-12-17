import pytest
import httpx
from aurix.server import app
from aurix.agents.personal_agent import (
    PersonalAssistantAgent,
    RiskTier,
    TaskStatus,
)
from aurix.devices.fleet_coordinator import (
    FleetCoordinator,
    DeviceActionCategory,
    DeviceActionRequest,
    DeviceActionRisk,
)




def test_personal_agent_dag_planning():
    agent = PersonalAssistantAgent()
    # 1. Organization request
    task1 = agent.create_task_plan("Organize my project files in demo_projects")
    assert task1.intent == "Project File Organization"
    assert len(task1.steps) == 3
    assert task1.requires_approval is False

    # 2. Email drafting with HIGH risk requirement
    task2 = agent.create_task_plan("Prepare an email draft and send it to partners")
    assert task2.intent == "Email Preparation & Dispatch"
    assert task2.requires_approval is True
    assert task2.status == TaskStatus.AWAITING_APPROVAL


def test_personal_agent_execution_and_approval_flow():
    agent = PersonalAssistantAgent()
    task = agent.create_task_plan("Prepare an email draft for executive team")
    assert task.status == TaskStatus.AWAITING_APPROVAL

    # Cannot execute until approved
    res = agent.execute_task(task.task_id)
    assert res.status == TaskStatus.AWAITING_APPROVAL

    # Grant human approval
    approved = agent.approve_task(task.task_id)
    assert approved is True
    assert task.status == TaskStatus.QUEUED

    # Execute approved task
    executed = agent.execute_task(task.task_id)
    assert executed.status == TaskStatus.COMPLETED
    assert executed.result_summary is not None


def test_personal_agent_cancellation():
    agent = PersonalAssistantAgent()
    task = agent.create_task_plan("Review my code and run the tests")
    assert task.status == TaskStatus.QUEUED

    cancelled = agent.cancel_task(task.task_id)
    assert cancelled is True
    assert task.status == TaskStatus.CANCELLED


def test_fleet_coordinator_enrollment_and_bounds():
    fleet = FleetCoordinator()
    # Enroll up to 15 devices
    for i in range(15):
        dev = fleet.enroll_device(
            device_id=f"node_{i}",
            hostname=f"laptop-{i}.local",
            os_name="windows",
        )
        assert dev.device_id == f"node_{i}"

    # 16th device should raise OverflowError enforcing 15-node boundary
    with pytest.raises(OverflowError):
        fleet.enroll_device("node_16", "laptop-16.local", "linux")


def test_fleet_online_offline_modes_and_reconciliation():
    fleet = FleetCoordinator()
    dev = fleet.enroll_device("dev_offline_test", "macbook-pro.local", "darwin")
    assert dev.is_online is True

    # Transition to OFFLINE
    fleet.set_device_connectivity("dev_offline_test", is_online=False)
    assert dev.is_online is False

    # Dispatch cloud-requiring action while offline -> should queue
    cloud_req = DeviceActionRequest(
        action_id="act_cloud_1",
        device_id="dev_offline_test",
        category=DeviceActionCategory.SANDBOX_EXEC,
        operation="run_remote_model",
        parameters={},
        risk_tier=DeviceActionRisk.LOW,
        requires_online=True,
    )
    res_cloud = fleet.dispatch_action(cloud_req)
    assert res_cloud["status"] == "QUEUED_OFFLINE"
    assert len(dev.offline_queue) == 1

    # Dispatch local offline-supported action -> executes locally
    local_req = DeviceActionRequest(
        action_id="act_local_1",
        device_id="dev_offline_test",
        category=DeviceActionCategory.FILE_MANAGEMENT,
        operation="local_index_files",
        parameters={},
        risk_tier=DeviceActionRisk.LOW,
        requires_online=False,
    )
    res_local = fleet.dispatch_action(local_req)
    assert res_local["status"] == "COMPLETED_OFFLINE"

    # Reconnect device -> triggers automatic reconciliation of offline queue
    fleet.set_device_connectivity("dev_offline_test", is_online=True)
    assert dev.is_online is True
    assert "act_cloud_1" in dev.completed_tasks
    assert len(dev.offline_queue) == 0


def test_device_action_risk_tier_enforcement():
    fleet = FleetCoordinator()
    dev = fleet.enroll_device("dev_sec_test", "desktop-tower.local", "windows")

    # HIGH risk action without approval must halt
    high_req = DeviceActionRequest(
        action_id="act_high_1",
        device_id="dev_sec_test",
        category=DeviceActionCategory.APP_LAUNCH,
        operation="deploy_production_build",
        parameters={},
        risk_tier=DeviceActionRisk.HIGH,
        approved_by_user=False,
    )
    res = fleet.dispatch_action(high_req)
    assert res["status"] == "AWAITING_APPROVAL"
    assert res["success"] is False

    # With explicit approval, it executes
    high_req.approved_by_user = True
    res_approved = fleet.dispatch_action(high_req)
    assert res_approved["success"] is True
    assert res_approved["status"] == "COMPLETED"


@pytest.mark.asyncio
async def test_personal_and_fleet_api_endpoints():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Personal Task Plan API
        plan_resp = await client.post("/api/personal/tasks/plan", json={
            "prompt": "Find a suitable meeting time with the team",
        })
        assert plan_resp.status_code == 200
        task_data = plan_resp.json()["task"]
        task_id = task_data["task_id"]
        assert task_data["intent"] == "Calendar Meeting Scheduling"

        # 2. Execute Task API
        exec_resp = await client.post(f"/api/personal/tasks/{task_id}/execute")
        assert exec_resp.status_code == 200
        assert exec_resp.json()["task"]["status"] == "Completed"

        # 3. Fleet API
        fleet_resp = await client.get("/api/devices/fleet")
        assert fleet_resp.status_code == 200
        assert "devices" in fleet_resp.json()
