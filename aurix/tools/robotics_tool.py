"""Universal Tool Gateway adapter for Robotics & IoT Edge Subsystem.

Provides safety-governed robotics operations including velocity commands,
hardware E-STOP controls, sensor telemetry ingestion, and MQTT messaging.
"""

from typing import Any, Dict, List, Optional
import uuid

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.robotics.safety_governor import (
    PhysicalSafetyGovernor,
    PhysicalSafetyBoundary,
    EStopState,
)
from aurix.robotics.ros_bridge import ROS2Bridge, ROSMessage
from aurix.robotics.sensor_telemetry import (
    SensorTelemetryAggregator,
    SensorType,
    SensorReading,
)
from aurix.robotics.mqtt_connector import MQTTBrokerClient, MQTTMessage


class RoboticsTool(BaseTool):
    """Tool adapter for ROS 2 actuator governance, physical E-STOP, and IoT telemetry."""

    name = "robotics"
    description = (
        "Controls physical robotics and IoT actuators with strict PhysicalSafetyGovernor enforcement, "
        "including /cmd_vel velocity limits, hardware E-STOP tripwires, sensor telemetry ingestion, "
        "and edge MQTT messaging."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        governor: Optional[PhysicalSafetyGovernor] = None,
        ros_bridge: Optional[ROS2Bridge] = None,
        telemetry_aggregator: Optional[SensorTelemetryAggregator] = None,
        mqtt_client: Optional[MQTTBrokerClient] = None,
    ):
        self.governor = governor or PhysicalSafetyGovernor()
        self.ros_bridge = ros_bridge or ROS2Bridge(governor=self.governor)
        self.telemetry_aggregator = telemetry_aggregator or SensorTelemetryAggregator(governor=self.governor)
        self.mqtt_client = mqtt_client or MQTTBrokerClient()

    def execute(
        self,
        action: str,
        linear_x: float = 0.0,
        angular_z: float = 0.0,
        reason: Optional[str] = None,
        supervisor_token: Optional[str] = None,
        sensor_type: Optional[str] = None,
        sensor_value: float = 0.0,
        sensor_unit: str = "m",
        limit: int = 10,
        mqtt_topic: Optional[str] = None,
        mqtt_payload: Optional[Dict[str, Any]] = None,
        mqtt_qos: int = 1,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes a robotics or IoT operation."""
        action_upper = action.strip().upper()

        if action_upper == "SEND_VELOCITY_COMMAND":
            if dry_run:
                is_safe, msg = self.governor.validate_velocity_command(linear_x, angular_z)
                return ToolResult(
                    success=is_safe,
                    output={
                        "dry_run": True,
                        "validated": is_safe,
                        "linear_x": linear_x,
                        "angular_z": angular_z,
                        "message": msg,
                    },
                    error=None if is_safe else msg,
                    dry_run=True,
                )

            success, message, ros_msg = self.ros_bridge.publish_cmd_vel(linear_x, angular_z)
            return ToolResult(
                success=success,
                output={
                    "linear_x": linear_x,
                    "angular_z": angular_z,
                    "message": message,
                    "ros_message": ros_msg.to_dict() if ros_msg else None,
                },
                error=None if success else message,
            )

        elif action_upper == "TRIGGER_ESTOP":
            trigger_reason = reason or "Operator emergency stop triggered via RoboticsTool."
            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "TRIGGER_ESTOP", "reason": trigger_reason},
                    dry_run=True,
                )
            self.governor.trigger_estop(trigger_reason)
            return ToolResult(
                success=True,
                output={
                    "status": "TRIGGERED_ESTOP",
                    "reason": trigger_reason,
                    "safety_status": self.governor.get_status(),
                },
            )

        elif action_upper == "RESET_ESTOP":
            token = supervisor_token or ""
            if dry_run:
                is_valid = (token == self.governor.supervisor_token)
                return ToolResult(
                    success=is_valid,
                    output={"dry_run": True, "token_valid": is_valid},
                    error=None if is_valid else "Invalid supervisor token.",
                    dry_run=True,
                )
            reset_ok = self.governor.reset_estop(token)
            return ToolResult(
                success=reset_ok,
                output={
                    "reset_success": reset_ok,
                    "safety_status": self.governor.get_status(),
                },
                error=None if reset_ok else "Unauthorized reset attempt: Invalid supervisor token.",
            )

        elif action_upper == "INGEST_SENSOR_READING":
            if not sensor_type:
                return ToolResult(success=False, output=None, error="sensor_type parameter is required.")
            try:
                st = SensorType(sensor_type.strip().upper())
            except ValueError:
                valid_types = [t.value for t in SensorType]
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Invalid sensor_type '{sensor_type}'. Must be one of: {valid_types}",
                )

            if dry_run:
                return ToolResult(
                    success=True,
                    output={
                        "dry_run": True,
                        "sensor_type": st.value,
                        "value": sensor_value,
                        "unit": sensor_unit,
                    },
                    dry_run=True,
                )

            reading = self.telemetry_aggregator.ingest_reading(
                sensor_type=st,
                value=sensor_value,
                unit=sensor_unit,
            )
            return ToolResult(
                success=True,
                output={
                    "reading": reading.to_dict(),
                    "estop_engaged": (self.governor.state == EStopState.TRIGGERED_ESTOP),
                    "governor_status": self.governor.get_status(),
                },
            )

        elif action_upper == "QUERY_TELEMETRY":
            readings = self.telemetry_aggregator.get_latest_readings(limit=limit)
            return ToolResult(
                success=True,
                output={
                    "count": len(readings),
                    "readings": [r.to_dict() for r in readings],
                },
            )

        elif action_upper == "MQTT_PUBLISH":
            topic = mqtt_topic or "aurix/edge/telemetry"
            payload = mqtt_payload or {}
            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "topic": topic, "payload": payload, "qos": mqtt_qos},
                    dry_run=True,
                )
            msg = self.mqtt_client.publish(topic=topic, payload=payload, qos=mqtt_qos)
            return ToolResult(
                success=True,
                output={"published_message": msg.to_dict()},
            )

        elif action_upper == "GET_SAFETY_STATUS":
            return ToolResult(
                success=True,
                output=self.governor.get_status(),
            )

        else:
            return ToolResult(
                success=False,
                output=None,
                error=(
                    f"Unknown action '{action}'. Supported actions: "
                    f"SEND_VELOCITY_COMMAND, TRIGGER_ESTOP, RESET_ESTOP, "
                    f"INGEST_SENSOR_READING, QUERY_TELEMETRY, MQTT_PUBLISH, GET_SAFETY_STATUS."
                ),
            )
