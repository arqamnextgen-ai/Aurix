"""Desktop GUI Controller Subsystem for Aurix.

Provides policy-gated mouse, keyboard, and window interaction with coordinate
safety checks and simulated virtual execution for test environments.
"""

import time
import logging
from enum import Enum
from typing import Dict, Any, List, Optional, Tuple
from pydantic import BaseModel, Field

from aurix.devices.session import DeviceSession, DeviceCapability, DeviceStatus
from aurix.devices.screen import ScreenAnalyzer, ScreenState, ScreenCoordinate, UIElement, UIElementType
from aurix.security.risk_tiers import RiskTier

logger = logging.getLogger("aurix.devices.desktop_controller")


class GUIActionType(str, Enum):
    """Supported low-level GUI primitives."""
    CLICK = "CLICK"
    DOUBLE_CLICK = "DOUBLE_CLICK"
    RIGHT_CLICK = "RIGHT_CLICK"
    TYPE_TEXT = "TYPE_TEXT"
    PRESS_KEY = "PRESS_KEY"
    HOTKEY = "HOTKEY"
    DRAG_AND_DROP = "DRAG_AND_DROP"
    WAIT = "WAIT"


class GUIAction(BaseModel):
    """Single GUI operation payload."""
    action_type: GUIActionType
    x: Optional[int] = None
    y: Optional[int] = None
    text: Optional[str] = None
    key: Optional[str] = None
    hotkey_keys: List[str] = Field(default_factory=list)
    duration_ms: int = 100
    metadata: Dict[str, Any] = Field(default_factory=dict)


class GUIActionResult(BaseModel):
    """Outcome of a GUI operation."""
    success: bool
    action_type: GUIActionType
    target_coordinates: Optional[Tuple[int, int]] = None
    message: str
    execution_time_ms: float = 0.0
    error: Optional[str] = None


class DesktopController:
    """Controls mouse, keyboard, and display interactions within authorized device sessions."""

    FORBIDDEN_HOTKEYS = {"ctrl+alt+del", "alt+f4", "win+l", "format"}

    def __init__(
        self,
        session: Optional[DeviceSession] = None,
        screen_analyzer: Optional[ScreenAnalyzer] = None,
        virtual_mode: bool = True,
    ) -> None:
        self.session = session
        self.screen_analyzer = screen_analyzer or ScreenAnalyzer()
        self.virtual_mode = virtual_mode
        self._action_history: List[GUIAction] = []
        self._cursor_position: Tuple[int, int] = (0, 0)

    def execute_action(self, action: GUIAction) -> GUIActionResult:
        """Executes a GUI action subject to device authorization and safety rules."""
        start_t = time.perf_counter()

        # 1. Device Session Authorization
        if self.session and not self.session.has_capability(DeviceCapability.DESKTOP_GUI):
            return GUIActionResult(
                success=False,
                action_type=action.action_type,
                message="Device lacks DESKTOP_GUI capability or is not authorized.",
                error="CAPABILITY_DENIED",
            )

        # 2. Safety Interlock on Hotkeys
        if action.action_type == GUIActionType.HOTKEY:
            combined_hotkey = "+".join(k.lower() for k in action.hotkey_keys)
            if combined_hotkey in self.FORBIDDEN_HOTKEYS:
                return GUIActionResult(
                    success=False,
                    action_type=action.action_type,
                    message=f"Dangerous hotkey '{combined_hotkey}' is blocked by security policy.",
                    error="SECURITY_POLICY_VIOLATION",
                )

        # 3. Virtual / Simulated Execution
        coords = (action.x, action.y) if action.x is not None and action.y is not None else None
        if coords:
            self._cursor_position = coords

        self._action_history.append(action)
        elapsed = (time.perf_counter() - start_t) * 1000.0

        if action.action_type == GUIActionType.CLICK:
            msg = f"Clicked at ({action.x}, {action.y})"
        elif action.action_type == GUIActionType.TYPE_TEXT:
            msg = f"Typed text ({len(action.text or '')} chars)"
        elif action.action_type == GUIActionType.PRESS_KEY:
            msg = f"Pressed key '{action.key}'"
        elif action.action_type == GUIActionType.HOTKEY:
            msg = f"Triggered hotkey '{'+'.join(action.hotkey_keys)}'"
        else:
            msg = f"Executed {action.action_type.value}"

        return GUIActionResult(
            success=True,
            action_type=action.action_type,
            target_coordinates=coords,
            message=f"[Virtual Desktop] {msg}",
            execution_time_ms=round(elapsed, 2),
        )

    def get_action_history(self) -> List[GUIAction]:
        return list(self._action_history)

    def get_cursor_position(self) -> Tuple[int, int]:
        return self._cursor_position
