"""MQTT Edge Client for Smart IoT Sensor & Actuator Telemetry.

Provides lightweight asynchronous telemetry streaming and control messaging
for IoT relays, industrial PLCs, and environmental sensor pods.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional
import uuid


@dataclass
class MQTTMessage:
    """An MQTT payload message."""
    message_id: str
    topic: str
    payload: Dict[str, Any]
    qos: int = 1
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "message_id": self.message_id,
            "topic": self.topic,
            "payload": self.payload,
            "qos": self.qos,
            "timestamp": self.timestamp,
        }


class MQTTBrokerClient:
    """Simulated production-grade MQTT client for edge IoT telemetry."""

    def __init__(self, broker_url: str = "mqtt://edge-hub.internal:1883", client_id: str = "aurix-iot-agent"):
        self.broker_url = broker_url
        self.client_id = client_id
        self.is_connected = True
        self._published: List[MQTTMessage] = []
        self._subscriptions: Dict[str, List[Callable[[MQTTMessage], None]]] = {}

    def publish(self, topic: str, payload: Dict[str, Any], qos: int = 1) -> MQTTMessage:
        """Publishes a payload to an MQTT topic."""
        msg = MQTTMessage(
            message_id=f"mqtt-{uuid.uuid4().hex[:8]}",
            topic=topic,
            payload=payload,
            qos=qos,
        )
        self._published.append(msg)
        for cb in self._subscriptions.get(topic, []):
            cb(msg)
        return msg

    def subscribe(self, topic: str, callback: Callable[[MQTTMessage], None]) -> None:
        """Subscribes to an MQTT topic."""
        self._subscriptions.setdefault(topic, []).append(callback)

    def get_published(self, topic: Optional[str] = None) -> List[MQTTMessage]:
        """Returns message history."""
        if topic:
            return [m for m in self._published if m.topic == topic]
        return list(self._published)
