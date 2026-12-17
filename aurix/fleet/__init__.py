"""Aurix Autonomous 15-Device Fleet Intelligence Package.

Provides mutual TLS enrollment for up to 15 laptops/edge nodes, hardware-affinity
distributed mission scheduling, and peer-to-peer gossip state synchronization.
"""

from aurix.fleet.enrollment import (
    DeviceType,
    DeviceStatus,
    HardwareSpecs,
    FleetDevice,
    DeviceEnrollmentManager,
)
from aurix.fleet.mission_controller import (
    WorkloadType,
    WorkloadTask,
    FleetMission,
    FleetMissionController,
)
from aurix.fleet.p2p_sync import (
    MeshStateRecord,
    P2PMeshSync,
)

__all__ = [
    "DeviceType",
    "DeviceStatus",
    "HardwareSpecs",
    "FleetDevice",
    "DeviceEnrollmentManager",
    "WorkloadType",
    "WorkloadTask",
    "FleetMission",
    "FleetMissionController",
    "MeshStateRecord",
    "P2PMeshSync",
]
