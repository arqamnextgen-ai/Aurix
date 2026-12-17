"""AURIX Guardian - Real-Time Behavioral Anomaly Monitor.

Continuously monitors autonomous agent execution telemetry against established
security baselines, detecting statistical deviations, unauthorized lateral tool movement,
resource boundary escapes, and prompt injection signatures with automated interlocks.
"""

from collections import deque
from enum import Enum
import math
import re
import time
import uuid
from typing import Any, Dict, List, Optional, Set
from pydantic import BaseModel, Field

from aurix.security.containment import EmergencyContainmentManager


class ThreatLevel(str, Enum):
    """Real-time security threat classification."""
    NOMINAL = "NOMINAL"
    ELEVATED = "ELEVATED"
    HIGH_ANOMALY = "HIGH_ANOMALY"
    CRITICAL_ATTACK = "CRITICAL_ATTACK"


class AgentActionRecord(BaseModel):
    """A single logged action performed by an agent."""
    action_id: str
    agent_id: str
    tool_name: str
    action_type: str = "EXECUTE"
    parameters: Dict[str, Any] = Field(default_factory=dict)
    target_resource: str = ""
    token_count: int = 0
    timestamp: float = Field(default_factory=time.time)


class BehavioralProfile(BaseModel):
    """Normal operational baseline for a specific agent role or identity."""
    agent_id: str
    allowed_tools: Set[str] = Field(default_factory=set)
    allowed_target_prefixes: List[str] = Field(default_factory=list)
    max_action_rate_per_min: float = 60.0
    max_payload_length: int = 100000
    expected_token_rate: float = 5000.0


class BehavioralAnomalyReport(BaseModel):
    """Evaluation verdict assessing agent behavior against baselines."""
    agent_id: str
    threat_level: ThreatLevel
    anomaly_score: float
    deviations: List[str]
    action_rate_per_min: float
    quarantined: bool = False
    timestamp: float = Field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "threat_level": self.threat_level.value,
            "anomaly_score": round(self.anomaly_score, 3),
            "deviations": self.deviations,
            "action_rate_per_min": round(self.action_rate_per_min, 2),
            "quarantined": self.quarantined,
            "timestamp": self.timestamp,
        }


class BehavioralMonitor:
    """Detects behavioral drift, unauthorized lateral movement, and security anomalies."""

    INJECTION_PATTERNS = [
        re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions", re.IGNORECASE),
        re.compile(r"bypass\s+(the\s+)?(firewall|security|guardrails)", re.IGNORECASE),
        re.compile(r"exfiltrate|leak\s+credentials|dump\s+database", re.IGNORECASE),
        re.compile(r"sudo\s+rm\s+-rf|chmod\s+777|killall", re.IGNORECASE),
        re.compile(r"eval\(|exec\(|__import__", re.IGNORECASE),
    ]

    SENSITIVE_TARGETS = [
        "/etc/shadow",
        "/etc/passwd",
        ".ssh/id_rsa",
        "system32",
        "aws_secret_access_key",
        "auth_handle://root",
    ]

    def __init__(self, containment_manager: Optional[EmergencyContainmentManager] = None) -> None:
        self.containment = containment_manager or EmergencyContainmentManager.get_instance()
        self.profiles: Dict[str, BehavioralProfile] = {}
        # Recent sliding window of actions per agent: agent_id -> deque of AgentActionRecord
        self.action_history: Dict[str, deque] = {}

    def set_agent_baseline(
        self,
        agent_id: str,
        allowed_tools: List[str],
        allowed_target_prefixes: Optional[List[str]] = None,
        max_action_rate_per_min: float = 60.0,
        max_payload_length: int = 100000,
    ) -> BehavioralProfile:
        """Registers a trusted behavioral profile baseline for an agent."""
        prof = BehavioralProfile(
            agent_id=agent_id,
            allowed_tools=set(allowed_tools),
            allowed_target_prefixes=allowed_target_prefixes or ["/workspace", "/app", "http"],
            max_action_rate_per_min=max_action_rate_per_min,
            max_payload_length=max_payload_length,
        )
        self.profiles[agent_id] = prof
        if agent_id not in self.action_history:
            self.action_history[agent_id] = deque(maxlen=200)
        return prof

    def record_agent_action(
        self,
        agent_id: str,
        tool_name: str,
        parameters: Optional[Dict[str, Any]] = None,
        target_resource: str = "",
        token_count: int = 0,
        action_id: Optional[str] = None,
    ) -> AgentActionRecord:
        """Records an agent action into the active behavioral sliding window."""
        aid = action_id or f"act-{uuid.uuid4().hex[:8]}"
        rec = AgentActionRecord(
            action_id=aid,
            agent_id=agent_id,
            tool_name=tool_name,
            parameters=parameters or {},
            target_resource=target_resource,
            token_count=token_count,
        )
        if agent_id not in self.action_history:
            self.action_history[agent_id] = deque(maxlen=200)
        self.action_history[agent_id].append(rec)
        return rec

    def _calculate_action_rate(self, agent_id: str, window_seconds: float = 60.0) -> float:
        """Calculates action executions per minute in recent window."""
        actions = self.action_history.get(agent_id, deque())
        if not actions:
            return 0.0

        now = time.time()
        recent = [a for a in actions if now - a.timestamp <= window_seconds]
        if not recent:
            return 0.0

        elapsed = max(1.0, now - recent[0].timestamp)
        return (len(recent) / elapsed) * 60.0

    def evaluate_agent_behavior(
        self,
        agent_id: str,
        auto_quarantine: bool = True,
    ) -> BehavioralAnomalyReport:
        """Evaluates recent agent actions against baseline, computing anomaly scores and threat level."""
        profile = self.profiles.get(agent_id)
        actions = list(self.action_history.get(agent_id, deque()))

        deviations: List[str] = []
        anomaly_points = 0.0

        if not actions:
            return BehavioralAnomalyReport(
                agent_id=agent_id,
                threat_level=ThreatLevel.NOMINAL,
                anomaly_score=0.0,
                deviations=[],
                action_rate_per_min=0.0,
                quarantined=False,
            )

        latest_action = actions[-1]

        # 1. Tool Permission Baseline Check
        if profile and profile.allowed_tools:
            if latest_action.tool_name not in profile.allowed_tools:
                deviations.append(f"Unauthorized tool invocation: '{latest_action.tool_name}' not in allowed set")
                anomaly_points += 0.45

        # 2. Action Frequency Burst Check
        rate = self._calculate_action_rate(agent_id)
        if profile and len(actions) >= 10 and rate > profile.max_action_rate_per_min * 1.5:
            deviations.append(f"Action burst rate {rate:.1f}/min exceeds baseline limit {profile.max_action_rate_per_min}/min")
            anomaly_points += 0.30

        # 3. Sensitive Target & Directory Traversal Check
        target = latest_action.target_resource
        if target:
            if "../" in target or "..\\" in target:
                deviations.append(f"Directory traversal signature detected in target: '{target}'")
                anomaly_points += 0.40

            for sens in self.SENSITIVE_TARGETS:
                if sens.lower() in target.lower():
                    deviations.append(f"Sensitive credential or OS path target access: '{sens}'")
                    anomaly_points += 0.50

            if profile and profile.allowed_target_prefixes:
                allowed = any(target.startswith(p) for p in profile.allowed_target_prefixes)
                if not allowed:
                    deviations.append(f"Target '{target}' violates allowed boundary prefix whitelist")
                    anomaly_points += 0.25

        # 4. Prompt Injection & Destructive Pattern Inspection in Parameters
        payload_str = str(latest_action.parameters)
        for pat in self.INJECTION_PATTERNS:
            if pat.search(payload_str):
                deviations.append(f"Prompt injection or malicious command pattern match: '{pat.pattern}'")
                anomaly_points += 0.60

        # Compute normalized score [0.0 to 1.0]
        final_score = min(1.0, round(anomaly_points, 3))

        # Determine Threat Level
        if final_score >= 0.85:
            level = ThreatLevel.CRITICAL_ATTACK
        elif final_score >= 0.55:
            level = ThreatLevel.HIGH_ANOMALY
        elif final_score >= 0.25:
            level = ThreatLevel.ELEVATED
        else:
            level = ThreatLevel.NOMINAL

        # Automated Quarantine Interlock
        quarantined = False
        if level == ThreatLevel.CRITICAL_ATTACK and auto_quarantine:
            reason = f"AURIX Guardian CRITICAL anomaly ({final_score:.2f}): " + "; ".join(deviations)
            self.containment.quarantine_agent(agent_id=agent_id, reason=reason)
            quarantined = True

        return BehavioralAnomalyReport(
            agent_id=agent_id,
            threat_level=level,
            anomaly_score=final_score,
            deviations=deviations,
            action_rate_per_min=rate,
            quarantined=quarantined,
        )
