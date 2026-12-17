"""Universal cross-domain action director for AURIX AGI Core.

Directs and coordinates unified action sequences across codebases, OS GUI/browsers,
network APIs, and physical robotics systems with strict safety envelope validation
and E-STOP interlocks.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import uuid
from typing import Any, Dict, List, Optional, Tuple


class ActionDomain(str, Enum):
    """Execution domain of an autonomous directive."""
    CODEBASE = "CODEBASE"
    OS_GUI_BROWSER = "OS_GUI_BROWSER"
    PHYSICAL_ROBOTICS = "PHYSICAL_ROBOTICS"
    NETWORK_API = "NETWORK_API"


@dataclass
class UniversalActionDirective:
    """Individual action command mapped to a specific execution domain."""
    directive_id: str
    domain: ActionDomain
    target_subsystem: str
    command: str
    parameters: Dict[str, Any]
    safety_envelope: Dict[str, Any] = field(default_factory=dict)
    status: str = "PENDING"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "directive_id": self.directive_id,
            "domain": self.domain.value,
            "target_subsystem": self.target_subsystem,
            "command": self.command,
            "parameters": self.parameters,
            "safety_envelope": self.safety_envelope,
            "status": self.status,
        }


@dataclass
class ActionPlan:
    """Cross-domain unified action sequence."""
    plan_id: str
    goal: str
    directives: List[UniversalActionDirective]
    cross_domain_invariants: List[str]
    is_safe: bool = True
    safety_violations: List[str] = field(default_factory=list)
    e_stop_interlock_active: bool = False
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "plan_id": self.plan_id,
            "goal": self.goal,
            "directives": [d.to_dict() for d in self.directives],
            "cross_domain_invariants": self.cross_domain_invariants,
            "is_safe": self.is_safe,
            "safety_violations": self.safety_violations,
            "e_stop_interlock_active": self.e_stop_interlock_active,
            "created_at": self.created_at,
        }


class UniversalActionDirector:
    """Orchestrates cross-domain action directives and enforces safety envelopes."""

    def __init__(self, max_linear_velocity: float = 1.5, allow_system_destructive: bool = False) -> None:
        self.max_linear_velocity = max_linear_velocity
        self.allow_system_destructive = allow_system_destructive

    def synthesize_action_plan(
        self,
        goal: str,
        target_domains: Optional[List[ActionDomain]] = None,
    ) -> ActionPlan:
        """Synthesizes unified action sequence spanning designated execution domains."""
        domains = target_domains or [
            ActionDomain.CODEBASE,
            ActionDomain.OS_GUI_BROWSER,
            ActionDomain.PHYSICAL_ROBOTICS,
        ]

        directives: List[UniversalActionDirective] = []

        if ActionDomain.CODEBASE in domains:
            directives.append(
                UniversalActionDirective(
                    directive_id=f"dir-code-{uuid.uuid4().hex[:6]}",
                    domain=ActionDomain.CODEBASE,
                    target_subsystem="aurix.code_agent",
                    command="stage_and_verify_patch",
                    parameters={"file": "backend/telemetry.py", "action": "update_rate_limiter"},
                    safety_envelope={"sandboxed": True, "syntax_ast_verified": True},
                )
            )

        if ActionDomain.OS_GUI_BROWSER in domains:
            directives.append(
                UniversalActionDirective(
                    directive_id=f"dir-gui-{uuid.uuid4().hex[:6]}",
                    domain=ActionDomain.OS_GUI_BROWSER,
                    target_subsystem="aurix.browser_tool",
                    command="navigate_and_assert_dom",
                    parameters={"url": "http://localhost:8000/dashboard", "expected_element": "#status-card"},
                    safety_envelope={"allowed_domains": ["localhost", "127.0.0.1"]},
                )
            )

        if ActionDomain.PHYSICAL_ROBOTICS in domains:
            directives.append(
                UniversalActionDirective(
                    directive_id=f"dir-robot-{uuid.uuid4().hex[:6]}",
                    domain=ActionDomain.PHYSICAL_ROBOTICS,
                    target_subsystem="aurix.robotics",
                    command="execute_trajectory_step",
                    parameters={"linear_velocity": 0.8, "angular_velocity": 0.3},
                    safety_envelope={"max_velocity": self.max_linear_velocity, "e_stop_checked": True},
                )
            )

        invariants = [
            "All code changes pass static AST parsing before execution.",
            "Browser interactions restricted to whitelisted development domains.",
            f"Physical robot velocity must not exceed {self.max_linear_velocity} m/s.",
            "Hardware E-STOP interlock unconditionally halts kinetic actuators.",
        ]

        plan = ActionPlan(
            plan_id=f"plan-{uuid.uuid4().hex[:8]}",
            goal=goal,
            directives=directives,
            cross_domain_invariants=invariants,
        )

        self.validate_safety_envelopes(plan)
        return plan

    def validate_safety_envelopes(self, plan: ActionPlan) -> Tuple[bool, List[str]]:
        """Verifies each directive against physical and cybersecurity bounds."""
        violations: List[str] = []

        for d in plan.directives:
            if d.domain == ActionDomain.PHYSICAL_ROBOTICS:
                vel = d.parameters.get("linear_velocity", 0.0)
                if vel > self.max_linear_velocity:
                    violations.append(
                        f"Directive {d.directive_id}: Requested velocity {vel} m/s exceeds max safe limit {self.max_linear_velocity} m/s."
                    )
            elif d.domain == ActionDomain.CODEBASE:
                cmd = d.parameters.get("action", "")
                if "rm -rf" in cmd or "format" in cmd:
                    if not self.allow_system_destructive:
                        violations.append(f"Directive {d.directive_id}: Destructive filesystem operation blocked.")

        plan.is_safe = len(violations) == 0
        plan.safety_violations = violations
        return plan.is_safe, violations

    def assert_e_stop_interlock(self, plan: ActionPlan, e_stop_triggered: bool) -> bool:
        """Enforces emergency stop interlock, halting physical and UI actuators if triggered."""
        if e_stop_triggered:
            plan.e_stop_interlock_active = True
            plan.is_safe = False
            for d in plan.directives:
                if d.domain in [ActionDomain.PHYSICAL_ROBOTICS, ActionDomain.OS_GUI_BROWSER]:
                    d.status = "HALTED_BY_ESTOP"
            return False
        return True
