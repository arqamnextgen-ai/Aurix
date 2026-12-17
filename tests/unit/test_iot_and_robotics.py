"""Unit tests for Milestone 17: IoT & Physical Robotics Intelligence Subsystem."""

import pytest
from aurix.robotics.safety_governor import (
    PhysicalSafetyBoundary,
    EStopState,
    PhysicalSafetyGovernor,
)
from aurix.robotics.ros_bridge import (
    ROSMessage,
    ROS2Bridge,
)
from aurix.robotics.sensor_telemetry import (
    SensorType,
    SensorReading,
    SensorTelemetryAggregator,
)
from aurix.robotics.mqtt_connector import (
    MQTTMessage,
    MQTTBrokerClient,
)
from aurix.tools.robotics_tool import RoboticsTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def test_physical_safety_boundary_defaults_and_dict():
    boundary = PhysicalSafetyBoundary()
    assert boundary.max_linear_velocity_mps == 1.5
    assert boundary.max_angular_velocity_radps == 2.0
    assert boundary.min_obstacle_distance_m == 0.35
    d = boundary.to_dict()
    assert d["max_linear_velocity_mps"] == 1.5
    assert d["geofence_x_range"] == [-50.0, 50.0]


def test_safety_governor_velocity_limits():
    gov = PhysicalSafetyGovernor()
    assert gov.state == EStopState.ARMED

    # Valid motion
    safe, msg = gov.validate_velocity_command(1.0, 0.5)
    assert safe is True

    # Linear overspeed
    safe, msg = gov.validate_velocity_command(2.5, 0.5)
    assert safe is False
    assert "exceeds max limit" in msg

    # Angular overspeed
    safe, msg = gov.validate_velocity_command(0.5, 3.5)
    assert safe is False
    assert "exceeds max limit" in msg


def test_safety_governor_geofence_and_estop_recovery():
    gov = PhysicalSafetyGovernor(supervisor_token="sec-auth-99")
    # Position inside geofence
    ok, msg = gov.validate_position(10.0, -10.0)
    assert ok is True

    # Position outside geofence triggers E-STOP
    ok, msg = gov.validate_position(100.0, 0.0)
    assert ok is False
    assert gov.state == EStopState.TRIGGERED_ESTOP

    # Commands rejected while E-STOP is active
    safe, m = gov.validate_velocity_command(0.2, 0.1)
    assert safe is False
    assert "TRIGGERED_ESTOP" in m

    # Unauthorized reset fails
    assert gov.reset_estop("wrong-token") is False
    assert gov.state == EStopState.TRIGGERED_ESTOP

    # Authorized reset succeeds
    assert gov.reset_estop("sec-auth-99") is True
    assert gov.state == EStopState.ARMED

    # Motion commands work again
    safe, m = gov.validate_velocity_command(0.2, 0.1)
    assert safe is True


def test_ros2_bridge_velocity_and_pubsub():
    gov = PhysicalSafetyGovernor()
    bridge = ROS2Bridge(governor=gov)

    received_msgs = []
    bridge.subscribe("/cmd_vel", lambda m: received_msgs.append(m))

    # Valid velocity command
    ok, reason, msg = bridge.publish_cmd_vel(0.8, -0.4)
    assert ok is True
    assert msg is not None
    assert msg.topic == "/cmd_vel"
    assert msg.payload["linear"]["x"] == 0.8
    assert len(received_msgs) == 1

    # Rejected when exceeding limits
    ok, reason, msg = bridge.publish_cmd_vel(5.0, 0.0)
    assert ok is False
    assert msg is None
    assert len(received_msgs) == 1


def test_sensor_telemetry_collision_tripwire():
    gov = PhysicalSafetyGovernor()
    aggregator = SensorTelemetryAggregator(governor=gov)

    # Normal distance reading
    r1 = aggregator.ingest_reading(SensorType.LIDAR_PROXIMITY, value=1.8, unit="m")
    assert r1.is_hazardous is False
    assert gov.state == EStopState.ARMED

    # Imminent collision breach (< 0.35m)
    r2 = aggregator.ingest_reading(SensorType.LIDAR_PROXIMITY, value=0.15, unit="m")
    assert r2.is_hazardous is True
    assert gov.state == EStopState.TRIGGERED_ESTOP
    assert "Obstacle collision imminent" in gov.get_status()["estop_reason"]


def test_sensor_telemetry_thermal_cutoff():
    gov = PhysicalSafetyGovernor()
    aggregator = SensorTelemetryAggregator(governor=gov)

    # Safe motor temp
    r1 = aggregator.ingest_reading(SensorType.THERMAL_SENSOR, value=52.0, unit="C")
    assert r1.is_hazardous is False

    # Overheated motor (> 75C)
    r2 = aggregator.ingest_reading(SensorType.THERMAL_SENSOR, value=88.5, unit="C")
    assert r2.is_hazardous is True
    assert gov.state == EStopState.TRIGGERED_ESTOP
    assert "Thermal overrun" in gov.get_status()["estop_reason"]


def test_mqtt_connector_publish_subscribe():
    mqtt = MQTTBrokerClient(broker_url="mqtt://gateway.local:1883")
    inbox = []
    mqtt.subscribe("aurix/telemetry/temp", lambda m: inbox.append(m))

    msg = mqtt.publish("aurix/telemetry/temp", {"celsius": 24.5})
    assert msg.topic == "aurix/telemetry/temp"
    assert len(inbox) == 1
    assert inbox[0].payload["celsius"] == 24.5


def test_robotics_tool_actions_and_gateway():
    tool = RoboticsTool()
    gateway = UniversalToolGateway()
    gateway.register_tool(tool)

    # 1. Status query
    status_res = tool.execute(action="GET_SAFETY_STATUS")
    assert status_res.success is True
    assert status_res.output["estop_state"] == "ARMED"

    # 2. Dry-run velocity command
    dry_res = tool.execute(action="SEND_VELOCITY_COMMAND", linear_x=0.5, angular_z=0.2, dry_run=True)
    assert dry_res.success is True
    assert dry_res.dry_run is True

    # 3. Live velocity command
    live_res = tool.execute(action="SEND_VELOCITY_COMMAND", linear_x=0.8, angular_z=-0.3)
    assert live_res.success is True
    assert live_res.output["ros_message"]["topic"] == "/cmd_vel"

    # 4. Ingest sensor reading and verify query
    tool.execute(action="INGEST_SENSOR_READING", sensor_type="BATTERY_TELEMETRY", sensor_value=94.2, sensor_unit="%")
    telemetry_res = tool.execute(action="QUERY_TELEMETRY", limit=5)
    assert telemetry_res.success is True
    assert telemetry_res.output["count"] >= 1

    # 5. E-STOP trigger and motion rejection
    estop_res = tool.execute(action="TRIGGER_ESTOP", reason="Manual operator override")
    assert estop_res.success is True
    motion_blocked = tool.execute(action="SEND_VELOCITY_COMMAND", linear_x=0.2, angular_z=0.0)
    assert motion_blocked.success is False

    # 6. E-STOP reset with supervisor token
    reset_res = tool.execute(action="RESET_ESTOP", supervisor_token=tool.governor.supervisor_token)
    assert reset_res.success is True

    # 7. Gateway dispatch
    req = ToolRequest(
        tool_name="robotics",
        arguments={"action": "MQTT_PUBLISH", "mqtt_topic": "aurix/actuator/ping", "mqtt_payload": {"ping": 1}},
    )
    gw_res = gateway.execute_request(req)
    assert gw_res.success is True
