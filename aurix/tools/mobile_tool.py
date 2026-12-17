"""Mobile Device Control Tool Adapter for Aurix Tool Gateway."""

from typing import Dict, Any, List, Optional
from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.devices.mobile_bridge import MobileDeviceBridge, MobileActionType


class MobileControlTool(BaseTool):
    """Executes governed gestures, app launches, and screenshots on mobile devices."""

    name = "mobile_control"
    description = "Controls authorized mobile devices via ADB/simulator (taps, swipes, app launches, screenshots)."
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(self, bridge: Optional[MobileDeviceBridge] = None) -> None:
        self.bridge = bridge or MobileDeviceBridge()

    def execute(
        self,
        action: str,
        package_name: Optional[str] = None,
        x: Optional[int] = None,
        y: Optional[int] = None,
        x2: Optional[int] = None,
        y2: Optional[int] = None,
        text: Optional[str] = None,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes the requested mobile device action."""
        try:
            action_type = MobileActionType(action.upper())
        except ValueError:
            return ToolResult(
                success=False,
                output=None,
                error=f"Unsupported mobile action '{action}'.",
            )

        res = self.bridge.execute_action(
            action_type=action_type,
            x=x,
            y=y,
            x2=x2,
            y2=y2,
            text=text,
            package_name=package_name,
        )

        return ToolResult(
            success=res.success,
            output=res.output,
            error=res.error,
            metadata={"platform": res.platform.value, "action": res.action_type.value},
        )

    def dry_run(self, **kwargs: Any) -> ToolResult:
        action = kwargs.get("action", "TAP")
        package = kwargs.get("package_name", "org.example.app")
        return ToolResult(
            success=True,
            output=f"[DRY_RUN] Would execute mobile action '{action}' on package '{package}'",
            dry_run=True,
            metadata={"simulated": True},
        )
