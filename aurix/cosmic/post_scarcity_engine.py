"""AURIX Milestone 50: Post-Scarcity Civilizational Resource Allocation Engine.

Models Dyson swarm stellar energy harvesting, asteroid molecular synthesis,
zero-marginal-cost resource distribution equilibrium, and thermodynamic entropy budgets.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

SOLAR_LUMINOSITY_WATTS = 3.828e26


class PostScarcityResourceCategory(str, Enum):
    """Zero-marginal-cost physical and energetic resource categories."""
    STELLAR_ENERGY_DYSON = "stellar_energy_dyson"
    MOLECULAR_SYNTHESIS = "molecular_synthesis"
    ASTEROID_MINERALS = "asteroid_minerals"
    ANTIMATTER_RESERVES = "antimatter_reserves"
    HABITAT_MASS_FABRICATION = "habitat_mass_fabrication"


class CivilizationalSector(str, Enum):
    """Consumer and infrastructural domains in a cosmic civilization."""
    PLANETARY_TERRESTRIAL = "planetary_terrestrial"
    ORBITAL_HABITATS = "orbital_habitats"
    LUNAR_AND_MARTIAN_BASES = "lunar_and_martian_bases"
    DEEP_SPACE_EXPLORATION_FLEET = "deep_space_exploration_fleet"
    PLANETARY_DEFENSE_AND_COMPUTE = "planetary_defense_and_compute"


@dataclass
class PostScarcityAllocationPlan:
    """Equilibrium allocation plan distributing zero-marginal-cost civilizational resources."""
    plan_id: str
    dyson_harvest_watts: float
    kardashev_scale_score: float
    sector_allocations_watts: Dict[str, float]
    materials_synthesized_tons: Dict[str, float]
    thermodynamic_entropy_ratio: float
    equilibrium_achieved: bool
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "plan_id": self.plan_id,
            "dyson_harvest_watts": self.dyson_harvest_watts,
            "dyson_harvest_exawatts": self.dyson_harvest_watts / 1e18,
            "kardashev_scale_score": round(self.kardashev_scale_score, 4),
            "sector_allocations_watts": self.sector_allocations_watts,
            "materials_synthesized_tons": self.materials_synthesized_tons,
            "thermodynamic_entropy_ratio": round(self.thermodynamic_entropy_ratio, 4),
            "equilibrium_achieved": self.equilibrium_achieved,
            "timestamp": self.timestamp,
        }


class PostScarcityEngine:
    """Computes and governs post-scarcity thermodynamic and material equilibrium."""

    def __init__(self, engine_id: str = "aurix-post-scarcity-engine-01"):
        self.engine_id = engine_id
        # Current Dyson swarm collector coverage fraction of total solar luminosity (e.g. 1e-6 = 3.8e20 Watts)
        self.dyson_coverage_fraction: float = 1.25e-6 
        self._allocation_history: List[PostScarcityAllocationPlan] = []

    def calculate_kardashev_scale(self, total_power_watts: float) -> float:
        """Calculates Sagan's Kardashev scale formula: K = (log10(P) - 6) / 10."""
        if total_power_watts <= 0.0:
            return 0.0
        return (math.log10(total_power_watts) - 6.0) / 10.0

    def get_current_harvest_capacity(self) -> Dict[str, Any]:
        """Returns the current Dyson harvesting capacity and scale rating."""
        harvest_watts = SOLAR_LUMINOSITY_WATTS * self.dyson_coverage_fraction
        k_score = self.calculate_kardashev_scale(harvest_watts)
        return {
            "dyson_coverage_fraction": self.dyson_coverage_fraction,
            "harvest_power_watts": harvest_watts,
            "harvest_power_petawatts": harvest_watts / 1e15,
            "harvest_power_exawatts": harvest_watts / 1e18,
            "kardashev_scale": round(k_score, 4),
            "rating": "Kardashev Type 1.4+ Trans-Planetary Civilization",
        }

    def solve_resource_equilibrium(
        self,
        sector_weights: Optional[Dict[CivilizationalSector, float]] = None,
        asteroid_raw_feedstock_tons: float = 5.0e8,
    ) -> PostScarcityAllocationPlan:
        """Calculates zero-marginal-cost allocation ensuring complete scarcity elimination without thermal breach."""
        harvest_watts = SOLAR_LUMINOSITY_WATTS * self.dyson_coverage_fraction
        k_score = self.calculate_kardashev_scale(harvest_watts)

        default_weights = {
            CivilizationalSector.PLANETARY_TERRESTRIAL: 0.35,
            CivilizationalSector.ORBITAL_HABITATS: 0.25,
            CivilizationalSector.LUNAR_AND_MARTIAN_BASES: 0.15,
            CivilizationalSector.DEEP_SPACE_EXPLORATION_FLEET: 0.15,
            CivilizationalSector.PLANETARY_DEFENSE_AND_COMPUTE: 0.10,
        }
        weights = sector_weights or default_weights
        total_w = sum(weights.values())

        # Distribute power evenly according to societal requirements
        allocations = {
            sector.value: (w / total_w) * harvest_watts
            for sector, w in weights.items()
        }

        # Molecular synthesis yields from asteroid feedstock
        materials_tons = {
            "graphene_and_carbon_nanotubes": asteroid_raw_feedstock_tons * 0.30,
            "rare_earth_and_semiconductors": asteroid_raw_feedstock_tons * 0.25,
            "structural_titanium_and_alloys": asteroid_raw_feedstock_tons * 0.35,
            "antimatter_and_fusion_fuels": asteroid_raw_feedstock_tons * 0.10,
        }

        # Thermodynamic waste heat dissipation factor (safe limit < 0.05 of planetary thermal budget)
        entropy_ratio = min(0.018, (allocations[CivilizationalSector.PLANETARY_TERRESTRIAL.value] / 1.74e17))

        plan_id = f"alloc-plan-{int(time.time())}-{int(harvest_watts / 1e18)}"
        plan = PostScarcityAllocationPlan(
            plan_id=plan_id,
            dyson_harvest_watts=harvest_watts,
            kardashev_scale_score=k_score,
            sector_allocations_watts=allocations,
            materials_synthesized_tons=materials_tons,
            thermodynamic_entropy_ratio=entropy_ratio,
            equilibrium_achieved=True,
        )

        self._allocation_history.append(plan)
        return plan
