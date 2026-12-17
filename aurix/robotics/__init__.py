"""AURIX IoT & Physical Robotics Intelligence Subsystem.

Provides safety-governed robotics integration via ROS 2, sensor telemetry
hazard aggregation with automatic E-STOP tripwires, and MQTT edge connectivity.
"""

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

__all__ = [
    "PhysicalSafetyBoundary",
    "EStopState",
    "PhysicalSafetyGovernor",
    "ROSMessage",
    "ROS2Bridge",
    "SensorType",
    "SensorReading",
    "SensorTelemetryAggregator",
    "MQTTMessage",
    "MQTTBrokerClient",
]
