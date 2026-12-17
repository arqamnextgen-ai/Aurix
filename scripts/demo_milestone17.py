"""Milestone 17 Demonstration: IoT & Physical Robotics Intelligence Subsystem.

Demonstrates:
1. Physical Safety Governor boundary enforcement (linear/angular speed caps).
2. ROS 2 bridge publishing velocity twist commands to /cmd_vel.
3. Proactive LiDAR sensor telemetry collision tripwire triggering automatic E-STOP.
4. Unbypassable motion block during TRIGGERED_ESTOP state.
5. Supervisor cryptographic token reset re-arming robotic actuators.
6. Edge IoT MQTT messaging and subscription dispatch.
7. UniversalToolGateway integration via RoboticsTool.
"""

import sys
import os
import json

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.robotics.safety_governor import (
    PhysicalSafetyBoundary,
    EStopState,
    PhysicalSafetyGovernor,
)
from aurix.robotics.ros_bridge import (
    ROS2Bridge,
    ROSMessage,
)
from aurix.robotics.sensor_telemetry import (
    SensorType,
    SensorReading,
    SensorTelemetryAggregator,
)
from aurix.robotics.mqtt_connector import (
    MQTTBrokerClient,
    MQTTMessage,
)
from aurix.tools.robotics_tool import RoboticsTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def run_demo():
    print("================================================================================")
    print("AURIX MILESTONE 17: IoT & Physical Robotics Intelligence Subsystem")
    print("================================================================================\n")

    # 1. Initialize Safety Governor with hard physical bounds
    boundary = PhysicalSafetyBoundary(
        max_linear_velocity_mps=1.5,
        max_angular_velocity_radps=2.0,
        min_obstacle_distance_m=0.40,
        max_temperature_celsius=75.0,
        geofence_x_range=(-30.0, 30.0),
        geofence_y_range=(-30.0, 30.0),
    )
    supervisor_token = "aurix-super-sec-2026"
    governor = PhysicalSafetyGovernor(boundary=boundary, supervisor_token=supervisor_token)
    ros_bridge = ROS2Bridge(governor=governor)
    telemetry = SensorTelemetryAggregator(governor=governor)
    mqtt_client = MQTTBrokerClient(broker_url="mqtt://industrial-edge.internal:1883")

    print("[1/5] Physical Safety Governor & ROS 2 Bridge Initialized")
    print(f"      Actuator State: {governor.state.value}")
    print(f"      Max Linear Velocity : {boundary.max_linear_velocity_mps} m/s")
    print(f"      Max Angular Velocity: {boundary.max_angular_velocity_radps} rad/s")
    print(f"      Obstacle Proximity  : {boundary.min_obstacle_distance_m} m")
    print(f"      Geofence Area       : X:{boundary.geofence_x_range}, Y:{boundary.geofence_y_range}\n")

    # 2. Velocity command verification and publishing
    print("[2/5] Testing Velocity Commands & Deterministic Boundary Enforcement")
    # Safe motion
    ok, reason, msg = ros_bridge.publish_cmd_vel(linear_x=0.8, angular_z=0.2)
    print(f"      Motion 1 (0.8 m/s, 0.2 rad/s): Success={ok} -> {reason}")
    print(f"      Published ROS Msg Topic: {msg.topic}, ID: {msg.message_id}")

    # Overspeed attempt (rejected by governor)
    ok, reason, msg = ros_bridge.publish_cmd_vel(linear_x=2.5, angular_z=0.0)
    print(f"      Motion 2 (2.5 m/s - Overspeed): Success={ok} -> [BLOCKED] {reason}\n")

    # 3. Sensor Telemetry & Proactive Collision E-STOP Tripwire
    print("[3/5] Telemetry Ingestion & Autonomous Collision Tripwire")
    # Ingest safe obstacle distance
    r1 = telemetry.ingest_reading(SensorType.LIDAR_PROXIMITY, value=2.4, unit="m")
    print(f"      LiDAR Ingestion: Distance = {r1.value}m -> Hazardous={r1.is_hazardous}")

    # Ingest dangerous obstacle distance (0.22m < 0.40m barrier)
    print("      [SIMULATION] Fast-approaching obstacle detected at 0.22m...")
    r2 = telemetry.ingest_reading(SensorType.LIDAR_PROXIMITY, value=0.22, unit="m")
    print(f"      LiDAR Ingestion: Distance = {r2.value}m -> Hazardous={r2.is_hazardous}")
    print(f"      [ALERT] Actuator State transitioned to: {governor.state.value}")
    print(f"      E-STOP Reason: {governor.get_status()['estop_reason']}")

    # Verify all subsequent motion commands are blocked
    ok, reason, _ = ros_bridge.publish_cmd_vel(linear_x=0.1, angular_z=0.0)
    print(f"      Attempting emergency nudge (0.1 m/s): Success={ok} -> [HALTED] {reason}")

    # Reset with supervisor authorization token
    print("      Attempting unauthorized reset ('bad-token')...")
    reset_ok = governor.reset_estop("bad-token")
    print(f"      Unauthorized Reset Result: {reset_ok} (State: {governor.state.value})")

    print(f"      Engaging authorized supervisor reset ('{supervisor_token}')...")
    reset_ok = governor.reset_estop(supervisor_token)
    print(f"      Authorized Reset Result: {reset_ok} (State: {governor.state.value})\n")

    # 4. Edge IoT MQTT Pub/Sub
    print("[4/5] Edge IoT MQTT Broker Client Telemetry Dispatch")
    received_mqtt = []
    mqtt_client.subscribe("factory/conveyor/alerts", lambda m: received_mqtt.append(m))
    msg_published = mqtt_client.publish(
        topic="factory/conveyor/alerts",
        payload={"event": "E_STOP_CLEARED", "resumed_by": "supervisor", "status": "ONLINE"},
    )
    print(f"      Published MQTT ID: {msg_published.message_id} to '{msg_published.topic}'")
    print(f"      Subscriber callback received {len(received_mqtt)} message(s): {received_mqtt[0].payload}\n")

    # 5. Universal Tool Gateway Integration via RoboticsTool
    print("[5/5] Universal Tool Gateway Governed Execution")
    tool = RoboticsTool(governor=governor, ros_bridge=ros_bridge, telemetry_aggregator=telemetry, mqtt_client=mqtt_client)
    gateway = UniversalToolGateway()
    gateway.register_tool(tool)

    req = ToolRequest(
        tool_name="robotics",
        arguments={
            "action": "SEND_VELOCITY_COMMAND",
            "linear_x": 0.5,
            "angular_z": 0.1,
            "dry_run": False,
        },
    )
    result = gateway.execute_request(req)
    print(f"      Gateway Tool Execution: Success={result.success}")
    print(f"      Gateway Response Output: {json.dumps(result.output, indent=6)}")

    print("\n================================================================================")
    print("AURIX MILESTONE 17 COMPLETED SUCCESSFULLY: ALL ROBOTICS & IoT CAPABILITIES ACTIVE")
    print("================================================================================")


if __name__ == "__main__":
    run_demo()
