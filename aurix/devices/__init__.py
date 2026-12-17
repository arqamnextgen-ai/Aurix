"""Device Subsystem - Foundation for authorized local and fleet device management."""

from aurix.devices.session import (
    DeviceSession,
    DeviceCapability,
    DevicePermission,
    DeviceStatus,
    DeviceRegistry,
)
from aurix.devices.screen import (
    ScreenCoordinate,
    UIElement,
    UIElementType,
    ScreenState,
    ScreenAnalyzer,
)
from aurix.devices.desktop_controller import (
    GUIActionType,
    GUIAction,
    GUIActionResult,
    DesktopController,
)
from aurix.devices.mobile_bridge import (
    MobilePlatform,
    MobileActionType,
    MobileActionResult,
    MobileDeviceBridge,
)

__all__ = [
    "DeviceSession",
    "DeviceCapability",
    "DevicePermission",
    "DeviceStatus",
    "DeviceRegistry",
    "ScreenCoordinate",
    "UIElement",
    "UIElementType",
    "ScreenState",
    "ScreenAnalyzer",
    "GUIActionType",
    "GUIAction",
    "GUIActionResult",
    "DesktopController",
    "MobilePlatform",
    "MobileActionType",
    "MobileDeviceBridge",
    "FleetCoordinator",
    "global_fleet_coordinator",
    "DeviceActionRequest",
    "DeviceActionRisk",
    "DeviceActionCategory",
]

from aurix.devices.fleet_coordinator import (
    FleetCoordinator,
    global_fleet_coordinator,
    DeviceActionRequest,
    DeviceActionRisk,
    DeviceActionCategory,
)

