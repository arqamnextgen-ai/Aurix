"""Unit tests for aurix.agents.communication."""

from aurix.agents.communication import AgentMessageBus, AgentMessage, MessageType


def test_agent_message_bus_direct_messaging():
    bus = AgentMessageBus()
    bus.register_agent("agent-alpha")
    bus.register_agent("agent-beta")

    msg = AgentMessage(
        sender_id="agent-alpha",
        recipient_id="agent-beta",
        message_type=MessageType.DELEGATION,
        payload={"task": "inspect_logs"},
    )
    bus.send_message(msg)

    # Beta receives message
    beta_inbox = bus.receive_messages("agent-beta")
    assert len(beta_inbox) == 1
    assert beta_inbox[0].sender_id == "agent-alpha"
    assert beta_inbox[0].payload["task"] == "inspect_logs"

    # Inbox cleared
    assert len(bus.receive_messages("agent-beta")) == 0


def test_agent_message_bus_broadcast():
    bus = AgentMessageBus()
    bus.register_agent("agent-1")
    bus.register_agent("agent-2")
    bus.register_agent("agent-3")

    msg = AgentMessage(
        sender_id="agent-1",
        recipient_id="broadcast",
        message_type=MessageType.STATUS_UPDATE,
        payload={"state": "PAUSED_FOR_APPROVAL"},
    )
    bus.send_message(msg)

    # Agent 2 and Agent 3 receive broadcast, sender does not
    assert len(bus.receive_messages("agent-2")) == 1
    assert len(bus.receive_messages("agent-3")) == 1
    assert len(bus.receive_messages("agent-1")) == 0


def test_agent_message_bus_subscriber():
    bus = AgentMessageBus()
    bus.register_agent("worker")
    pushed = []

    bus.subscribe("worker", lambda m: pushed.append(m.payload.get("data")))

    msg = AgentMessage(
        sender_id="supervisor",
        recipient_id="worker",
        message_type=MessageType.DELEGATION,
        payload={"data": "urgent_packet"},
    )
    bus.send_message(msg)

    assert pushed == ["urgent_packet"]
