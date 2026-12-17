"""Environment Health Monitoring and Autonomous Trigger Engine for Aurix.

Evaluates threshold-based rules against the live World State Graph and
dispatches automated trigger events for agent swarm deployment, rollback, or alerting.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid

from aurix.world.environment_graph import (
    EnvironmentStateGraph,
    NodeType,
    NodeStatus,
)


@dataclass
class HealthRule:
    """Policy rule defining conditions under which autonomous action is triggered."""
    rule_id: str
    name: str
    target_action: str
    status_threshold: NodeStatus = NodeStatus.CRITICAL
    node_type: Optional[NodeType] = None
    target_node_id: Optional[str] = None
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Serializes rule to dictionary."""
        return {
            "rule_id": self.rule_id,
            "name": self.name,
            "target_action": self.target_action,
            "status_threshold": self.status_threshold.value,
            "node_type": self.node_type.value if self.node_type else None,
            "target_node_id": self.target_node_id,
            "description": self.description,
        }


@dataclass
class TriggerEvent:
    """Record of an activated trigger requiring autonomous execution or notification."""
    trigger_id: str
    rule_id: str
    node_id: str
    action: str
    node_name: str
    current_status: str
    details: Dict[str, Any] = field(default_factory=dict)
    triggered_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes trigger event to dictionary."""
        return {
            "trigger_id": self.trigger_id,
            "rule_id": self.rule_id,
            "node_id": self.node_id,
            "action": self.action,
            "node_name": self.node_name,
            "current_status": self.current_status,
            "details": self.details,
            "triggered_at": self.triggered_at,
        }


class EnvironmentTriggerEngine:
    """Continuously evaluates environment health invariants and dispatches triggers."""

    def __init__(self, graph: Optional[EnvironmentStateGraph] = None):
        self.graph = graph or EnvironmentStateGraph()
        self._rules: Dict[str, HealthRule] = {}
        self._fired_triggers: List[TriggerEvent] = []
        self._active_node_breaches: Dict[str, str] = {}  # (rule_id:node_id) -> timestamp

    def register_rule(self, rule: HealthRule) -> None:
        """Registers a health rule."""
        self._rules[rule.rule_id] = rule

    def get_rules(self) -> List[HealthRule]:
        """Returns all registered health rules."""
        return list(self._rules.values())

    def evaluate_rules(self) -> List[TriggerEvent]:
        """Evaluates all registered rules against the current graph topology."""
        new_events: List[TriggerEvent] = []

        for rule in self._rules.values():
            for node_id, node in self.graph._nodes.items():
                # Filter by target_node_id if set
                if rule.target_node_id and rule.target_node_id != node_id:
                    continue

                # Filter by node_type if set
                if rule.node_type and rule.node_type != node.node_type:
                    continue

                # Check threshold breach
                breached = False
                if rule.status_threshold == NodeStatus.CRITICAL:
                    breached = (node.status == NodeStatus.CRITICAL)
                elif rule.status_threshold == NodeStatus.DEGRADED:
                    breached = (node.status in [NodeStatus.DEGRADED, NodeStatus.CRITICAL])

                breach_key = f"{rule.rule_id}:{node_id}:{node.status.value}"

                if breached and breach_key not in self._active_node_breaches:
                    evt = TriggerEvent(
                        trigger_id=f"trig-{uuid.uuid4().hex[:8]}",
                        rule_id=rule.rule_id,
                        node_id=node_id,
                        action=rule.target_action,
                        node_name=node.name,
                        current_status=node.status.value,
                        details={
                            "rule_name": rule.name,
                            "rule_threshold": rule.status_threshold.value,
                            "node_type": node.node_type.value,
                        },
                    )
                    self._fired_triggers.append(evt)
                    self._active_node_breaches[breach_key] = evt.triggered_at
                    new_events.append(evt)

        return new_events

    def get_fired_triggers(self) -> List[TriggerEvent]:
        """Returns history of all fired trigger events."""
        return list(self._fired_triggers)
