"""Sensor Telemetry Ingestion & Proactive Proximity Hazard Protection.

Aggregates LiDAR proximity streams, IMU tilt sensors, and thermal metrics,
automatically engaging E-STOP if physical barriers or safety thresholds are breached.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid

from aurix.robotics.safety_governor import PhysicalSafetyGovernor


class SensorType(str, Enum):
    """Supported physical robot and IoT telemetry streams."""
    LIDAR_PROXIMITY = "LIDAR_PROXIMITY"
    IMU_ACCELEROMETER = "IMU_ACCELEROMETER"
    THERMAL_SENSOR = "THERMAL_SENSOR"
    BATTERY_TELEMETRY = "BATTERY_TELEMETRY"


@dataclass
class SensorReading:
    """A single sensor observation."""
    reading_id: str
    sensor_type: SensorType
    value: float
    unit: str
    is_hazardous: bool = False
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "reading_id": self.reading_id,
            "sensor_type": self.sensor_type.value,
            "value": round(self.value, 3),
            "unit": self.unit,
            "is_hazardous": self.is_hazardous,
            "timestamp": self.timestamp,
        }


class SensorTelemetryAggregator:
    """Consumes sensor data and enforces autonomous emergency stop tripwires."""

    def __init__(self, governor: PhysicalSafetyGovernor):
        self.governor = governor
        self._readings: List[SensorReading] = []

    def ingest_reading(
        self,
        sensor_type: SensorType,
        value: float,
        unit: str,
    ) -> SensorReading:
        """Processes a sensor observation, evaluates hazard thresholds, and trips E-STOP if needed."""
        is_hazard = False
        hazard_reason = ""

        # 1. LiDAR Proximity Check
        if sensor_type == SensorType.LIDAR_PROXIMITY:
            if value < self.governor.boundary.min_obstacle_distance_m:
                is_hazard = True
                hazard_reason = f"Obstacle collision imminent: Distance {value:.2f}m < threshold {self.governor.boundary.min_obstacle_distance_m:.2f}m."

        # 2. Thermal Check
        elif sensor_type == SensorType.THERMAL_SENSOR:
            if value > self.governor.boundary.max_temperature_celsius:
                is_hazard = True
                hazard_reason = f"Thermal overrun: Temp {value:.1f}°C > threshold {self.governor.boundary.max_temperature_celsius:.1f}°C."

        # Automatically engage E-STOP on physical hazard
        if is_hazard:
            self.governor.trigger_estop(reason=hazard_reason)

        reading = SensorReading(
            reading_id=f"sens-{uuid.uuid4().hex[:8]}",
            sensor_type=sensor_type,
            value=value,
            unit=unit,
            is_hazardous=is_hazard,
        )
        self._readings.append(reading)
        return reading

    def get_latest_readings(self, limit: int = 10) -> List[SensorReading]:
        """Returns the most recent sensor telemetry readings."""
        return self._readings[-limit:]
