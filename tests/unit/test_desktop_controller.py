"""Unit tests for aurix.devices.desktop_controller."""

from aurix.devices.desktop_controller import (
    DesktopController,
    GUIAction,
    GUIActionType,
)
from aurix.devices.session import DeviceSession, DeviceCapability, DevicePermission


def test_desktop_controller_click_and_type():
    controller = DesktopController(virtual_mode=True)

    # Click action
    click_act = GUIAction(action_type=GUIActionType.CLICK, x=500, y=300)
    res_click = controller.execute_action(click_act)
    assert res_click.success is True
    assert res_click.target_coordinates == (500, 300)
    assert controller.get_cursor_position() == (500, 300)

    # Type action
    type_act = GUIAction(action_type=GUIActionType.TYPE_TEXT, text="Hello Aurix")
    res_type = controller.execute_action(type_act)
    assert res_type.success is True
    assert "Typed text" in res_type.message


def test_desktop_controller_forbidden_hotkeys():
    controller = DesktopController(virtual_mode=True)

    bad_hotkey = GUIAction(action_type=GUIActionType.HOTKEY, hotkey_keys=["alt", "f4"])
    res = controller.execute_action(bad_hotkey)
    assert res.success is False
    assert res.error == "SECURITY_POLICY_VIOLATION"


def test_desktop_controller_capability_check():
    # Session without DESKTOP_GUI capability
    session = DeviceSession(
        device_id="headless-node",
        hostname="cloud-runner",
        os_name="Linux",
        capabilities={DeviceCapability.TERMINAL_EXECUTION},
        permissions=DevicePermission(allowed_capabilities={DeviceCapability.TERMINAL_EXECUTION}),
    )
    controller = DesktopController(session=session, virtual_mode=True)

    click_act = GUIAction(action_type=GUIActionType.CLICK, x=100, y=100)
    res = controller.execute_action(click_act)
    assert res.success is False
    assert res.error == "CAPABILITY_DENIED"
