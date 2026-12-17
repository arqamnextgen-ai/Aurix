"""Mobile Device Bridge Subsystem for Aurix.

Provides policy-controlled interaction with Android (ADB) and iOS mobile devices,
enabling automated testing, gesture execution, and screen captures within strict app boundaries.
"""

import time
import logging
from enum import Enum
from typing import Dict, Any, List, Optional, Tuple
from pydantic import BaseModel, Field

logger = logging.getLogger("aurix.devices.mobile_bridge")


class MobilePlatform(str, Enum):
    """Supported mobile platforms."""
    ANDROID_ADB = "ANDROID_ADB"
    IOS_SIMULATOR = "IOS_SIMULATOR"


class MobileActionType(str, Enum):
    """Supported mobile action primitives."""
    TAP = "TAP"
    SWIPE = "SWIPE"
    TYPE_TEXT = "TYPE_TEXT"
    PRESS_KEY = "PRESS_KEY"
    LAUNCH_APP = "LAUNCH_APP"
    STOP_APP = "STOP_APP"
    SCREEN_CAPTURE = "SCREEN_CAPTURE"


class MobileActionResult(BaseModel):
    """Outcome of a mobile command."""
    success: bool
    platform: MobilePlatform
    action_type: MobileActionType
    output: str
    error: Optional[str] = None
    execution_time_ms: float = 0.0


class MobileDeviceBridge:
    """Manages mobile device operations with app boundary sandboxing."""

    FORBIDDEN_PACKAGES = {"com.android.settings", "com.google.android.gms", "system"}

    def __init__(
        self,
        device_id: str = "emulator-5554",
        platform: MobilePlatform = MobilePlatform.ANDROID_ADB,
        allowed_packages: Optional[List[str]] = None,
        virtual_mode: bool = True,
    ) -> None:
        self.device_id = device_id
        self.platform = platform
        self.allowed_packages = allowed_packages or ["*"]
        self.virtual_mode = virtual_mode
        self._current_app: Optional[str] = None

    def execute_action(
        self,
        action_type: MobileActionType,
        x: Optional[int] = None,
        y: Optional[int] = None,
        x2: Optional[int] = None,
        y2: Optional[int] = None,
        text: Optional[str] = None,
        package_name: Optional[str] = None,
    ) -> MobileActionResult:
        """Executes a mobile operation subject to security whitelist and package checks."""
        start_t = time.perf_counter()

        # Check package restrictions
        if package_name:
            if package_name in self.FORBIDDEN_PACKAGES:
                return MobileActionResult(
                    success=False,
                    platform=self.platform,
                    action_type=action_type,
                    output="",
                    error=f"Security Policy: Interaction with system package '{package_name}' is blocked.",
                )
            if "*" not in self.allowed_packages and package_name not in self.allowed_packages:
                return MobileActionResult(
                    success=False,
                    platform=self.platform,
                    action_type=action_type,
                    output="",
                    error=f"Security Policy: Package '{package_name}' not in allowed_packages whitelist.",
                )

        if action_type == MobileActionType.LAUNCH_APP:
            self._current_app = package_name
            msg = f"Launched application '{package_name}' on {self.device_id}"
        elif action_type == MobileActionType.TAP:
            msg = f"Tapped screen at ({x}, {y}) on {self.device_id}"
        elif action_type == MobileActionType.SWIPE:
            msg = f"Swiped from ({x}, {y}) to ({x2}, {y2}) on {self.device_id}"
        elif action_type == MobileActionType.TYPE_TEXT:
            msg = f"Typed text '{text}' on {self.device_id}"
        elif action_type == MobileActionType.SCREEN_CAPTURE:
            msg = f"Captured screenshot: /sandbox/mobile_screenshots/{self.device_id}_screen.png"
        else:
            msg = f"Executed {action_type.value} on {self.device_id}"

        elapsed = (time.perf_counter() - start_t) * 1000.0
        return MobileActionResult(
            success=True,
            platform=self.platform,
            action_type=action_type,
            output=f"[Virtual Mobile Bridge] {msg}",
            execution_time_ms=round(elapsed, 2),
        )

    def get_current_app(self) -> Optional[str]:
        return self._current_app
