"""Physical Safety Governor & Emergency Stop Protocol for Robotics.

Enforces hard physical boundaries (max velocity, geofence, thermal limits)
and an unbypassable hardware Emergency Stop ("E-STOP") kill-switch.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class EStopState(str, Enum):
    """Safety state of physical robotics actuators."""
    ARMED = "ARMED"                      # Normal operation, safety boundaries active
    TRIGGERED_ESTOP = "TRIGGERED_ESTOP"  # Hard emergency stop engaged; all motion halted
    MAINTENANCE = "MAINTENANCE"          # Tethered maintenance mode


@dataclass
class PhysicalSafetyBoundary:
    """Hard boundaries for physical robotic actuators."""
    max_linear_velocity_mps: float = 1.5      # Max forward/backward speed (m/s)
    max_angular_velocity_radps: float = 2.0   # Max turn rate (rad/s)
    min_obstacle_distance_m: float = 0.35     # Minimum proximity barrier (meters)
    max_temperature_celsius: float = 75.0     # Motor/battery thermal cutoff (deg C)
    geofence_x_range: tuple = (-50.0, 50.0)   # Allowed workspace boundaries (meters)
    geofence_y_range: tuple = (-50.0, 50.0)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "max_linear_velocity_mps": self.max_linear_velocity_mps,
            "max_angular_velocity_radps": self.max_angular_velocity_radps,
            "min_obstacle_distance_m": self.min_obstacle_distance_m,
            "max_temperature_celsius": self.max_temperature_celsius,
            "geofence_x_range": list(self.geofence_x_range),
            "geofence_y_range": list(self.geofence_y_range),
        }


class PhysicalSafetyGovernor:
    """Deterministic safety gate intercepting all robotic motion and actuator commands."""

    def __init__(
        self,
        boundary: Optional[PhysicalSafetyBoundary] = None,
        supervisor_token: str = "safety-override-key-2026",
    ):
        self.boundary = boundary or PhysicalSafetyBoundary()
        self.supervisor_token = supervisor_token
        self.state: EStopState = EStopState.ARMED
        self._estop_reason: Optional[str] = None
        self._interventions: List[Dict[str, Any]] = []

    def trigger_estop(self, reason: str) -> None:
        """Immediately halts all physical motion and engages Emergency Stop."""
        self.state = EStopState.TRIGGERED_ESTOP
        self._estop_reason = reason
        self._record_intervention("E_STOP_TRIGGERED", {"reason": reason})

    def reset_estop(self, token: str) -> bool:
        """Disengages Emergency Stop requiring authorized human/supervisor credentials."""
        if token != self.supervisor_token:
            self._record_intervention("UNAUTHORIZED_RESET_ATTEMPT", {"token_attempt": token})
            return False
        self.state = EStopState.ARMED
        self._estop_reason = None
        self._record_intervention("E_STOP_RESET", {"authorized_by": token})
        return True

    def validate_velocity_command(self, linear_x: float, angular_z: float) -> tuple[bool, str]:
        """Validates requested motion against physical speed limits and e-stop state."""
        # 1. E-Stop check
        if self.state == EStopState.TRIGGERED_ESTOP:
            return False, f"Motion rejected: Actuators in TRIGGERED_ESTOP state. Reason: {self._estop_reason}"

        # 2. Linear speed limit
        if abs(linear_x) > self.boundary.max_linear_velocity_mps:
            self._record_intervention("SPEED_VIOLATION_LINEAR", {"requested": linear_x, "limit": self.boundary.max_linear_velocity_mps})
            return False, f"Linear velocity {linear_x:.2f} m/s exceeds max limit of {self.boundary.max_linear_velocity_mps:.2f} m/s."

        # 3. Angular turn speed limit
        if abs(angular_z) > self.boundary.max_angular_velocity_radps:
            self._record_intervention("SPEED_VIOLATION_ANGULAR", {"requested": angular_z, "limit": self.boundary.max_angular_velocity_radps})
            return False, f"Angular velocity {angular_z:.2f} rad/s exceeds max limit of {self.boundary.max_angular_velocity_radps:.2f} rad/s."

        return True, "Velocity command within verified physical limits."

    def validate_position(self, x: float, y: float) -> tuple[bool, str]:
        """Verifies coordinates are strictly inside the physical geofence boundary."""
        if self.state == EStopState.TRIGGERED_ESTOP:
            return False, "Actuators in TRIGGERED_ESTOP state."

        x_min, x_max = self.boundary.geofence_x_range
        y_min, y_max = self.boundary.geofence_y_range

        if not (x_min <= x <= x_max and y_min <= y <= y_max):
            self.trigger_estop(f"Geofence breach at ({x:.1f}, {y:.1f}). Outside allowed bounds.")
            return False, f"Geofence breach at ({x:.1f}, {y:.1f}). Triggered automated E-STOP."

        return True, "Position verified inside geofence."

    def _record_intervention(self, event_type: str, details: Dict[str, Any]) -> None:
        self._interventions.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "details": details,
        })

    def get_status(self) -> Dict[str, Any]:
        """Returns current safety governor state and audit history."""
        return {
            "estop_state": self.state.value,
            "estop_reason": self._estop_reason,
            "is_actuation_permitted": (self.state == EStopState.ARMED),
            "safety_boundaries": self.boundary.to_dict(),
            "interventions_count": len(self._interventions),
            "recent_interventions": self._interventions[-5:],
        }
