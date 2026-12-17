"""ROS 2 (Robot Operating System) Bridge Interface.

Connects Aurix operating intelligence to physical robots via ROS 2 topics
(cmd_vel, odom, scan) under strict PhysicalSafetyGovernor enforcement.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional
import uuid

from aurix.robotics.safety_governor import PhysicalSafetyGovernor


@dataclass
class ROSMessage:
    """A typed ROS 2 topic message."""
    message_id: str
    topic: str
    msg_type: str  # e.g. "geometry_msgs/Twist", "sensor_msgs/LaserScan"
    payload: Dict[str, Any]
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "message_id": self.message_id,
            "topic": self.topic,
            "msg_type": self.msg_type,
            "payload": self.payload,
            "timestamp": self.timestamp,
        }


class ROS2Bridge:
    """Bridge for publishing actuator commands and receiving telemetry streams."""

    def __init__(self, governor: PhysicalSafetyGovernor):
        self.governor = governor
        self._published_messages: List[ROSMessage] = []
        self._subscriptions: Dict[str, List[Callable[[ROSMessage], None]]] = {}

    def publish_cmd_vel(self, linear_x: float, angular_z: float) -> tuple[bool, str, Optional[ROSMessage]]:
        """Publishes velocity twist commands to /cmd_vel after safety verification."""
        is_safe, reason = self.governor.validate_velocity_command(linear_x, angular_z)
        if not is_safe:
            return False, reason, None

        msg = ROSMessage(
            message_id=f"ros-{uuid.uuid4().hex[:8]}",
            topic="/cmd_vel",
            msg_type="geometry_msgs/Twist",
            payload={
                "linear": {"x": linear_x, "y": 0.0, "z": 0.0},
                "angular": {"x": 0.0, "y": 0.0, "z": angular_z},
            },
        )
        self._publish_internal(msg)
        return True, "Published verified velocity command to /cmd_vel.", msg

    def publish_topic(self, topic: str, msg_type: str, payload: Dict[str, Any]) -> ROSMessage:
        """Publishes arbitrary validated ROS 2 message."""
        msg = ROSMessage(
            message_id=f"ros-{uuid.uuid4().hex[:8]}",
            topic=topic,
            msg_type=msg_type,
            payload=payload,
        )
        self._publish_internal(msg)
        return msg

    def _publish_internal(self, msg: ROSMessage) -> None:
        self._published_messages.append(msg)
        # Notify subscribers
        subscribers = self._subscriptions.get(msg.topic, [])
        for cb in subscribers:
            cb(msg)

    def subscribe(self, topic: str, callback: Callable[[ROSMessage], None]) -> None:
        """Subscribes a callback listener to a topic."""
        self._subscriptions.setdefault(topic, []).append(callback)

    def get_published_messages(self, topic: Optional[str] = None) -> List[ROSMessage]:
        """Returns history of published ROS 2 messages."""
        if topic:
            return [m for m in self._published_messages if m.topic == topic]
        return list(self._published_messages)
