"""Unit tests for aurix.devices.mobile_bridge."""

from aurix.devices.mobile_bridge import (
    MobileDeviceBridge,
    MobilePlatform,
    MobileActionType,
)


def test_mobile_bridge_app_lifecycle_and_gestures():
    bridge = MobileDeviceBridge(
        device_id="pixel-8-pro",
        platform=MobilePlatform.ANDROID_ADB,
        allowed_packages=["com.aurix.testsuite", "org.example.demo"],
    )

    # Launch app
    res_launch = bridge.execute_action(
        action_type=MobileActionType.LAUNCH_APP,
        package_name="com.aurix.testsuite",
    )
    assert res_launch.success is True
    assert bridge.get_current_app() == "com.aurix.testsuite"

    # Tap gesture
    res_tap = bridge.execute_action(
        action_type=MobileActionType.TAP,
        x=200,
        y=450,
    )
    assert res_tap.success is True
    assert "Tapped screen at (200, 450)" in res_tap.output


def test_mobile_bridge_security_package_rejection():
    bridge = MobileDeviceBridge(
        device_id="pixel-8-pro",
        platform=MobilePlatform.ANDROID_ADB,
    )

    # System settings modification blocked
    bad_res = bridge.execute_action(
        action_type=MobileActionType.LAUNCH_APP,
        package_name="com.android.settings",
    )
    assert bad_res.success is False
    assert "blocked" in bad_res.error
