"""AURIX Milestone 50: Delay-Tolerant Interstellar Communication Bridge.

Provides delay-tolerant networking (DTN), relativistic light-cone latency compensation,
and Lorentz-invariant timestamp synchronization across deep space and interstellar nodes.
"""

from __future__ import annotations

import hashlib
import math
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

SPEED_OF_LIGHT_KM_S = 299792.458
AU_IN_KM = 149597870.7


class CelestialNodeLocation(str, Enum):
    """Recognized celestial and interstellar node operating positions."""
    EARTH_ORBITAL_RING = "earth_orbital_ring"
    LUNAR_GATEWAY = "lunar_gateway"
    LAGRANGE_L2_OUTPOST = "lagrange_l2_outpost"
    MARS_COLONY_RELAY = "mars_colony_relay"
    JUPITER_TROJAN_ARRAY = "jupiter_trojan_array"
    KUIPER_BELT_HUB = "kuiper_belt_hub"
    OORT_CLOUD_PROBE = "oort_cloud_probe"
    ALPHA_CENTAURI_EXPEDITION = "alpha_centauri_expedition"


# Approximate mean radial distance from Earth in Astronomical Units (AU)
CELESTIAL_DISTANCES_AU: Dict[CelestialNodeLocation, float] = {
    CelestialNodeLocation.EARTH_ORBITAL_RING: 0.00028,
    CelestialNodeLocation.LUNAR_GATEWAY: 0.00257,
    CelestialNodeLocation.LAGRANGE_L2_OUTPOST: 0.01000,
    CelestialNodeLocation.MARS_COLONY_RELAY: 1.52400,
    CelestialNodeLocation.JUPITER_TROJAN_ARRAY: 5.20400,
    CelestialNodeLocation.KUIPER_BELT_HUB: 39.5000,
    CelestialNodeLocation.OORT_CLOUD_PROBE: 1000.000,
    CelestialNodeLocation.ALPHA_CENTAURI_EXPEDITION: 276166.0,
}


@dataclass
class CosmicPacketBundle:
    """Delay-tolerant cryptographic bundle payload for deep space routing."""
    bundle_id: str
    source: CelestialNodeLocation
    destination: CelestialNodeLocation
    payload: Dict[str, Any]
    creation_timestamp_earth: float
    relativistic_velocity_ratio: float = 0.0  # v / c (0.0 to 0.999)
    lorentz_gamma: float = 1.0
    ttl_hours: float = 8760.0  # 1 year default
    status: str = "EN_ROUTE"
    proof_signature: str = ""
    hops: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "bundle_id": self.bundle_id,
            "source": self.source.value,
            "destination": self.destination.value,
            "payload": self.payload,
            "creation_timestamp_earth": self.creation_timestamp_earth,
            "relativistic_velocity_ratio": self.relativistic_velocity_ratio,
            "lorentz_gamma": self.lorentz_gamma,
            "ttl_hours": self.ttl_hours,
            "status": self.status,
            "proof_signature": self.proof_signature,
            "hops": self.hops,
        }


class DelayTolerantInterstellarBridge:
    """Orchestrates store-and-forward transmission across relativistic cosmic light cones."""

    def __init__(self, bridge_id: str = "aurix-interstellar-bridge-01"):
        self.bridge_id = bridge_id
        self._bundle_buffer: Dict[str, CosmicPacketBundle] = {}
        self._delivered_bundles: Dict[str, CosmicPacketBundle] = {}
        self._relay_node_health: Dict[CelestialNodeLocation, float] = {
            loc: 1.0 for loc in CelestialNodeLocation
        }

    @staticmethod
    def calculate_lorentz_gamma(velocity_ratio: float) -> float:
        """Calculates the relativistic Lorentz factor gamma = 1 / sqrt(1 - (v/c)^2)."""
        v_clamped = max(0.0, min(0.99999, velocity_ratio))
        return 1.0 / math.sqrt(1.0 - (v_clamped ** 2))

    @staticmethod
    def calculate_one_way_light_time_seconds(
        origin: CelestialNodeLocation,
        target: CelestialNodeLocation,
    ) -> float:
        """Calculates one-way light speed latency in seconds between celestial locations."""
        dist_origin = CELESTIAL_DISTANCES_AU.get(origin, 0.0)
        dist_target = CELESTIAL_DISTANCES_AU.get(target, 0.0)
        # Approximate delta distance in AU
        delta_au = abs(dist_target - dist_origin)
        delta_km = delta_au * AU_IN_KM
        return delta_km / SPEED_OF_LIGHT_KM_S

    def create_and_dispatch_bundle(
        self,
        source: CelestialNodeLocation,
        destination: CelestialNodeLocation,
        payload: Dict[str, Any],
        velocity_ratio: float = 0.0,
        ttl_hours: float = 8760.0,
    ) -> CosmicPacketBundle:
        """Packages data into a delay-tolerant relativistic bundle and routes it."""
        gamma = self.calculate_lorentz_gamma(velocity_ratio)
        now_ts = time.time()
        
        bundle_seed = f"{source.value}->{destination.value}:{now_ts}:{payload}"
        bundle_id = f"bundle-{hashlib.sha256(bundle_seed.encode()).hexdigest()[:12]}"
        proof_signature = hashlib.sha256(f"SIG:{bundle_id}:{gamma}".encode()).hexdigest()

        bundle = CosmicPacketBundle(
            bundle_id=bundle_id,
            source=source,
            destination=destination,
            payload=payload,
            creation_timestamp_earth=now_ts,
            relativistic_velocity_ratio=velocity_ratio,
            lorentz_gamma=gamma,
            ttl_hours=ttl_hours,
            status="QUEUED_FOR_PROPAGATION",
            proof_signature=proof_signature,
            hops=[source.value],
        )

        self._bundle_buffer[bundle_id] = bundle
        return bundle

    def route_and_deliver_bundle(
        self,
        bundle_id: str,
        simulate_delivery: bool = True,
    ) -> Tuple[bool, Dict[str, Any]]:
        """Simulates store-and-forward relay propagation and relativistic time correction."""
        if bundle_id not in self._bundle_buffer:
            return False, {"error": f"Bundle {bundle_id} not found in transit buffer."}

        bundle = self._bundle_buffer[bundle_id]
        one_way_light_sec = self.calculate_one_way_light_time_seconds(bundle.source, bundle.destination)
        
        # Calculate relativistic proper time on the carrier vs coordinate time on Earth
        dilated_propagation_sec = one_way_light_sec * bundle.lorentz_gamma

        # Determine intermediate relay hops
        potential_hops: List[str] = []
        if bundle.destination == CelestialNodeLocation.ALPHA_CENTAURI_EXPEDITION:
            potential_hops = [
                CelestialNodeLocation.LAGRANGE_L2_OUTPOST.value,
                CelestialNodeLocation.KUIPER_BELT_HUB.value,
                CelestialNodeLocation.OORT_CLOUD_PROBE.value,
                bundle.destination.value,
            ]
        elif bundle.destination == CelestialNodeLocation.MARS_COLONY_RELAY:
            potential_hops = [
                CelestialNodeLocation.EARTH_ORBITAL_RING.value,
                bundle.destination.value,
            ]
        else:
            potential_hops = [bundle.destination.value]

        for hop in potential_hops:
            if not bundle.hops or bundle.hops[-1] != hop:
                bundle.hops.append(hop)

        if simulate_delivery:
            bundle.status = "DELIVERED_AND_VERIFIED"
            self._delivered_bundles[bundle_id] = bundle
            del self._bundle_buffer[bundle_id]

        return True, {
            "bundle_id": bundle_id,
            "one_way_light_time_seconds": round(one_way_light_sec, 3),
            "one_way_light_time_hours": round(one_way_light_sec / 3600.0, 4),
            "lorentz_gamma": round(bundle.lorentz_gamma, 4),
            "dilated_proper_latency_seconds": round(dilated_propagation_sec, 3),
            "route_hops": bundle.hops,
            "status": bundle.status,
            "source": bundle.source.value,
            "destination": bundle.destination.value,
        }

    def get_link_telemetry(self) -> Dict[str, Any]:
        """Provides operational status of cosmic relays and in-flight bundles."""
        return {
            "active_relays_count": len(self._relay_node_health),
            "in_flight_bundles": len(self._bundle_buffer),
            "delivered_bundles": len(self._delivered_bundles),
            "nodes": {loc.value: {"health": health, "distance_au": CELESTIAL_DISTANCES_AU[loc]} 
                      for loc, health in self._relay_node_health.items()},
        }
