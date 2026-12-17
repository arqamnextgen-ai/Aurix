"""Desktop GUI Tool Adapter for Aurix Tool Gateway."""

from typing import Dict, Any, List, Optional
from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.devices.desktop_controller import DesktopController, GUIAction, GUIActionType


class DesktopGUITool(BaseTool):
    """Executes governed mouse, keyboard, and display interactions."""

    name = "desktop_gui"
    description = "Controls mouse clicks, keyboard text input, and window hotkeys on authorized desktop."
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(self, controller: Optional[DesktopController] = None) -> None:
        self.controller = controller or DesktopController()

    def execute(
        self,
        action: str,
        x: Optional[int] = None,
        y: Optional[int] = None,
        text: Optional[str] = None,
        key: Optional[str] = None,
        hotkey_keys: Optional[List[str]] = None,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes the requested desktop GUI action."""
        try:
            action_type = GUIActionType(action.upper())
        except ValueError:
            return ToolResult(
                success=False,
                output=None,
                error=f"Unsupported GUI action '{action}'.",
            )

        gui_action = GUIAction(
            action_type=action_type,
            x=x,
            y=y,
            text=text,
            key=key,
            hotkey_keys=hotkey_keys or [],
        )

        res = self.controller.execute_action(gui_action)
        return ToolResult(
            success=res.success,
            output=res.message,
            error=res.error,
            metadata={"action_type": res.action_type.value, "coordinates": res.target_coordinates},
        )

    def dry_run(self, **kwargs: Any) -> ToolResult:
        action = kwargs.get("action", "CLICK")
        x = kwargs.get("x", 100)
        y = kwargs.get("y", 200)
        return ToolResult(
            success=True,
            output=f"[DRY_RUN] Would execute desktop action '{action}' at ({x}, {y})",
            dry_run=True,
            metadata={"simulated": True},
        )
