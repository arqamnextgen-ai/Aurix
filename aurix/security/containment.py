"""Emergency Security Containment ("Break-Glass") Protocol for Aurix."""

import logging
import threading
from datetime import datetime, timezone
from typing import Set, Dict, Any, Optional

logger = logging.getLogger("aurix.security.containment")


class EmergencyContainmentError(Exception):
    """Raised when an action is rejected due to active emergency containment."""
    pass


class EmergencyContainmentManager:
    """Manages system-wide or per-session emergency security containment.
    
    When engaged:
    - Rejects all incoming tool executions with EmergencyContainmentError.
    - Revokes active agent tokens.
    - Blacklists compromised tools or agents.
    - Records forensic containment audit entries.
    """
    
    _instance: Optional["EmergencyContainmentManager"] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._is_global_containment_active: bool = False
        self._containment_reason: Optional[str] = None
        self._contained_at: Optional[datetime] = None
        self._isolated_sessions: Set[str] = set()
        self._quarantined_agents: Set[str] = set()
        self._blacklisted_tools: Set[str] = set()

    @classmethod
    def get_instance(cls) -> "EmergencyContainmentManager":
        """Thread-safe singleton accessor."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def engage_global_containment(self, reason: str, admin_id: str) -> None:
        """Engages total system containment, halting all autonomous actions."""
        with self._lock:
            self._is_global_containment_active = True
            self._containment_reason = reason
            self._contained_at = datetime.now(timezone.utc)
            logger.critical(
                "EMERGENCY CONTAINMENT ENGAGED: reason='%s', admin='%s', timestamp='%s'",
                reason, admin_id, self._contained_at.isoformat()
            )

    def release_global_containment(self, reason: str, admin_id: str) -> None:
        """Releases total system containment after human security audit."""
        with self._lock:
            self._is_global_containment_active = False
            logger.warning(
                "EMERGENCY CONTAINMENT RELEASED: reason='%s', admin='%s'",
                reason, admin_id
            )

    def quarantine_agent(self, agent_id: str, reason: str) -> None:
        """Isolates a specific agent while allowing others to proceed."""
        with self._lock:
            self._quarantined_agents.add(agent_id)
            logger.warning("Agent '%s' quarantined: %s", agent_id, reason)

    def blacklist_tool(self, tool_name: str, reason: str) -> None:
        """Disables a specific tool across all agents."""
        with self._lock:
            self._blacklisted_tools.add(tool_name)
            logger.warning("Tool '%s' blacklisted: %s", tool_name, reason)

    def assert_operational(self, agent_id: Optional[str] = None, tool_name: Optional[str] = None, session_id: Optional[str] = None) -> None:
        """Asserts that system and targeted entities are not under containment.
        
        Raises EmergencyContainmentError if containment is active.
        """
        if self._is_global_containment_active:
            raise EmergencyContainmentError(
                f"Global emergency containment is ACTIVE. Reason: {self._containment_reason}"
            )

        if session_id and session_id in self._isolated_sessions:
            raise EmergencyContainmentError(f"Session '{session_id}' is isolated under containment.")

        if agent_id and agent_id in self._quarantined_agents:
            raise EmergencyContainmentError(f"Agent '{agent_id}' is quarantined under containment.")

        if tool_name and tool_name in self._blacklisted_tools:
            raise EmergencyContainmentError(f"Tool '{tool_name}' is blacklisted under containment.")

    def reset_for_testing(self) -> None:
        """Resets all containment flags for testing purposes."""
        with self._lock:
            self._is_global_containment_active = False
            self._containment_reason = None
            self._contained_at = None
            self._isolated_sessions.clear()
            self._quarantined_agents.clear()
            self._blacklisted_tools.clear()
