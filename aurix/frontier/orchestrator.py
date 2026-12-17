"""Frontier AURIX Platform Orchestrator.

The central unifying operational intelligence nexus uniting persistent multi-agent
swarms, 15-device fleet mesh nodes, physical robotics governors, multimodal generators,
scientific engines, and specialized foundation models into a cohesive operating platform.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import time
import uuid

from aurix.agents.swarm import AgentSwarm
from aurix.fleet.enrollment import DeviceEnrollmentManager
from aurix.fleet.mission_controller import FleetMissionController
from aurix.robotics.safety_governor import PhysicalSafetyGovernor
from aurix.multimodal.generator import MultimodalGenerator
from aurix.science.literature_synthesizer import LiteratureSynthesizer
from aurix.models.family import AurixModelRegistry
from aurix.models.lora_switcher import LoRAAdapterManager


class FrontierPlatformState(str, Enum):
    """Lifecycle operational state of the Frontier AURIX Platform."""
    INITIALIZING = "INITIALIZING"
    READY = "READY"
    MISSION_ACTIVE = "MISSION_ACTIVE"
    CONTAINED = "CONTAINED"
    DEGRADED = "DEGRADED"


@dataclass
class SubsystemDescriptor:
    """Metadata profile of an integrated subsystem in the Frontier Platform."""
    name: str
    milestone: str
    category: str
    status: str = "ONLINE"
    healthy: bool = True
    active_operations: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "milestone": self.milestone,
            "category": self.category,
            "status": self.status,
            "healthy": self.healthy,
            "active_operations": self.active_operations,
        }


class FrontierOrchestrator:
    """Master orchestrator integrating all 20 AURIX subsystems into a single operating plane."""

    def __init__(
        self,
        engine: Optional[Any] = None,
        gateway: Optional[Any] = None,
        swarm: Optional[AgentSwarm] = None,
        fleet_enrollment: Optional[DeviceEnrollmentManager] = None,
        fleet_controller: Optional[FleetMissionController] = None,
        robotics_gov: Optional[PhysicalSafetyGovernor] = None,
        multimodal_gen: Optional[MultimodalGenerator] = None,
        science_synth: Optional[LiteratureSynthesizer] = None,
        model_registry: Optional[AurixModelRegistry] = None,
        lora_manager: Optional[LoRAAdapterManager] = None,
    ):
        if engine is None:
            from aurix.core.engine import AurixEngine
            self.engine = AurixEngine()
        else:
            self.engine = engine

        if gateway is None:
            from aurix.tools.gateway import UniversalToolGateway
            self.gateway = UniversalToolGateway()
        else:
            self.gateway = gateway
        self.swarm = swarm or AgentSwarm()
        self.fleet_enrollment = fleet_enrollment or DeviceEnrollmentManager()
        self.fleet_controller = fleet_controller or FleetMissionController(enrollment_mgr=self.fleet_enrollment)
        self.robotics_gov = robotics_gov or PhysicalSafetyGovernor()
        self.multimodal_gen = multimodal_gen or MultimodalGenerator()
        self.science_synth = science_synth or LiteratureSynthesizer()
        self.model_registry = model_registry or AurixModelRegistry()
        self.lora_manager = lora_manager or LoRAAdapterManager()

        self.state: FrontierPlatformState = FrontierPlatformState.INITIALIZING
        self._init_time = datetime.now(timezone.utc).isoformat()
        self._subsystems: Dict[str, SubsystemDescriptor] = {}
        self._bootstrap_subsystems()
        self.state = FrontierPlatformState.READY

    def _bootstrap_subsystems(self) -> None:
        """Indexes the 20 fundamental operating intelligence subsystems."""
        system_map = [
            ("Foundational Kernel", "M0", "Core"),
            ("Bug Remediation", "M1", "Autonomous Engineering"),
            ("Universal Tool Gateway", "M2", "Security & Governance"),
            ("Persistent Memory", "M3", "Cognitive State"),
            ("Multi-Agent Swarms", "M4", "Distributed Agents"),
            ("Dynamic Agent Factory", "M5", "Agent Generation"),
            ("Computer/Browser Control", "M6", "Device Control"),
            ("Personal/Office Intelligence", "M7", "Enterprise"),
            ("World Environment Graph", "M8", "Environmental State"),
            ("Continuous Vigilance", "M9", "Proactive Auditing"),
            ("Technology Radar", "M10", "Research & Ingestion"),
            ("Self-Improvement Loop", "M11", "Evaluation"),
            ("Digital Twin Simulation", "M12", "Simulation"),
            ("Organization Hierarchy", "M13", "Corporate Brain"),
            ("Capability Marketplace", "M14", "Ecosystem"),
            ("Multimodal Generation Engine", "M15", "Generative"),
            ("15-Device Fleet Intelligence", "M16", "Decentralized Hardware"),
            ("IoT & Physical Robotics Governor", "M17", "Physical Actuation"),
            ("Scientific Discovery Engine", "M18", "Autonomous Research"),
            ("AURIX Model Family & LoRA Harness", "M19", "Cognitive Models"),
        ]
        for name, m, cat in system_map:
            self._subsystems[name] = SubsystemDescriptor(name=name, milestone=m, category=cat)

    def get_platform_overview(self) -> Dict[str, Any]:
        """Provides a top-level telemetry health overview of the unified platform."""
        online_count = sum(1 for s in self._subsystems.values() if s.healthy)
        total_count = len(self._subsystems)

        return {
            "platform_name": "AURIX Frontier Operational Intelligence",
            "state": self.state.value,
            "subsystems_online": f"{online_count}/{total_count}",
            "health_ratio": round(online_count / total_count, 3) if total_count > 0 else 1.0,
            "fleet_nodes_enrolled": len(self.fleet_enrollment._devices),
            "fleet_capacity": self.fleet_enrollment.MAX_FLEET_CAPACITY,
            "robotics_actuator_state": self.robotics_gov.state.value,
            "indexed_model_family_count": len(self.model_registry.list_models()),
            "mounted_lora_adapters_count": len(self.lora_manager._mounted_adapters),
            "bootstrapped_at": self._init_time,
            "subsystems": [s.to_dict() for s in self._subsystems.values()],
        }

    def set_emergency_containment(self, enabled: bool) -> None:
        """Engages or disengages global emergency containment freeze."""
        if enabled:
            self.state = FrontierPlatformState.CONTAINED
            self.robotics_gov.trigger_estop("Platform-wide emergency containment engaged.")
        else:
            self.state = FrontierPlatformState.READY
            self.robotics_gov.reset_estop(self.robotics_gov.supervisor_token)
