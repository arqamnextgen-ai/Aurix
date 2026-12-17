"""Inter-Agent Communication Protocol and Message Bus for Aurix.

Provides structured message contracts (Agent RPC), direct messaging,
broadcast channels, and auditable communication histories between agents.
"""

import time
import uuid
import logging
from enum import Enum
from typing import Dict, Any, List, Optional, Callable
from pydantic import BaseModel, Field

logger = logging.getLogger("aurix.agents.communication")


class MessageType(str, Enum):
    """Types of messages exchanged in multi-agent swarms."""
    DELEGATION = "DELEGATION"
    TASK_RESULT = "TASK_RESULT"
    REVIEW_REQUEST = "REVIEW_REQUEST"
    REVIEW_RESPONSE = "REVIEW_RESPONSE"
    CONSENSUS_PROPOSAL = "CONSENSUS_PROPOSAL"
    CONSENSUS_VOTE = "CONSENSUS_VOTE"
    STATUS_UPDATE = "STATUS_UPDATE"
    QUERY = "QUERY"
    QUERY_RESPONSE = "QUERY_RESPONSE"


class AgentMessage(BaseModel):
    """Structured message passed between agents."""
    message_id: str = Field(default_factory=lambda: f"msg-{uuid.uuid4().hex[:10]}")
    sender_id: str
    recipient_id: str  # specific agent_id or 'broadcast'
    message_type: MessageType
    conversation_id: str = Field(default_factory=lambda: f"conv-{uuid.uuid4().hex[:8]}")
    payload: Dict[str, Any] = Field(default_factory=dict)
    reply_to: Optional[str] = None
    timestamp: float = Field(default_factory=time.time)


class AgentMessageBus:
    """Hub for direct messaging, broadcasting, and message history routing."""

    def __init__(self) -> None:
        self._inboxes: Dict[str, List[AgentMessage]] = {}  # agent_id -> messages
        self._history: List[AgentMessage] = []
        self._subscribers: Dict[str, List[Callable[[AgentMessage], None]]] = {}

    def register_agent(self, agent_id: str) -> None:
        """Registers an agent inbox."""
        if agent_id not in self._inboxes:
            self._inboxes[agent_id] = []
            self._subscribers[agent_id] = []

    def send_message(self, message: AgentMessage) -> None:
        """Dispatches an AgentMessage to a recipient or broadcasts to all agents."""
        self._history.append(message)
        logger.debug(
            "AgentMessage: [%s -> %s] Type: %s",
            message.sender_id,
            message.recipient_id,
            message.message_type.value,
        )

        if message.recipient_id == "broadcast":
            for agent_id, inbox in self._inboxes.items():
                if agent_id != message.sender_id:
                    inbox.append(message)
                    self._notify_subscribers(agent_id, message)
        else:
            if message.recipient_id not in self._inboxes:
                self.register_agent(message.recipient_id)
            self._inboxes[message.recipient_id].append(message)
            self._notify_subscribers(message.recipient_id, message)

    def receive_messages(self, agent_id: str, clear: bool = True) -> List[AgentMessage]:
        """Fetches pending messages for an agent."""
        inbox = self._inboxes.get(agent_id, [])
        messages = list(inbox)
        if clear:
            self._inboxes[agent_id] = []
        return messages

    def subscribe(self, agent_id: str, callback: Callable[[AgentMessage], None]) -> None:
        """Registers an asynchronous push listener for an agent."""
        if agent_id not in self._subscribers:
            self._subscribers[agent_id] = []
        self._subscribers[agent_id].append(callback)

    def _notify_subscribers(self, agent_id: str, message: AgentMessage) -> None:
        for cb in self._subscribers.get(agent_id, []):
            try:
                cb(message)
            except Exception as exc:
                logger.warning("Subscriber callback error for %s: %s", agent_id, str(exc))

    def get_conversation_history(self, conversation_id: str) -> List[AgentMessage]:
        """Returns ordered messages belonging to a conversation."""
        return [m for m in self._history if m.conversation_id == conversation_id]

    def get_total_message_count(self) -> int:
        return len(self._history)
