"""Unit tests for aurix.devices.session."""

import pytest
from aurix.devices.session import (
    DeviceRegistry,
    DeviceCapability,
    DevicePermission,
    DeviceStatus,
)


def test_device_enrollment_and_capabilities():
    registry = DeviceRegistry()
    session = registry.enroll_device(
        device_id="laptop-alpha",
        hostname="dev-thinkpad",
        os_name="Windows 11",
        capabilities=[DeviceCapability.TEST_RUNNER, DeviceCapability.FILE_MUTATION],
    )

    assert session.device_id == "laptop-alpha"
    assert session.status == DeviceStatus.ONLINE_IDLE
    assert session.has_capability(DeviceCapability.TEST_RUNNER) is True
    assert session.has_capability(DeviceCapability.GPU_ACCELERATION) is False


def test_device_fleet_capacity_limit():
    registry = DeviceRegistry()
    for i in range(15):
        registry.enroll_device(
            device_id=f"node-{i}",
            hostname=f"host-{i}",
            os_name="Linux",
            capabilities=[DeviceCapability.TEST_RUNNER],
        )

    assert len(registry.list_devices()) == 15

    # 16th device must fail to enforce 15-device bound
    with pytest.raises(OverflowError):
        registry.enroll_device(
            device_id="node-16",
            hostname="host-16",
            os_name="Linux",
            capabilities=[DeviceCapability.TEST_RUNNER],
        )


def test_device_quarantine():
    registry = DeviceRegistry()
    session = registry.enroll_device(
        device_id="untrusted-worker",
        hostname="vm-box",
        os_name="Ubuntu",
        capabilities=[DeviceCapability.TERMINAL_EXECUTION],
    )

    assert session.has_capability(DeviceCapability.TERMINAL_EXECUTION) is True

    # Quarantine device
    registry.quarantine_device("untrusted-worker", reason="Detected anomalous egress")
    assert session.status == DeviceStatus.QUARANTINED
    # In quarantined status, capability checks must return False
    assert session.has_capability(DeviceCapability.TERMINAL_EXECUTION) is False
