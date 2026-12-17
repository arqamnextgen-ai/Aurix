"""AURIX Specialized Foundation & Frontier Model Family.

Defines the 10 specialized models in the AURIX family:
- ORIGIN   : Master reasoning & software architecture
- NOVA     : Ultra-fast low-latency real-time inference
- QUANTA   : Mathematical logic, formal methods & causal inference
- SPECTRA  : Multimodal vision, UI screen reasoning & diagrams
- VECTOR   : Code synthesis, AST transforms & autonomous debugging
- GENESIS  : Dynamic agent factory & prompt synthesis
- SYNAPSE  : Multi-agent swarm consensus & communication routing
- ENTROPY  : Scientific discovery, literature review & hypothesis generation
- EPOCH    : Long-context episodic memory compression & retrieval
- APEX     : Frontier orchestrator & general cognitive master
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import uuid

from aurix.models.base import ModelCapability


class AurixModelId(str, Enum):
    """The 10 specialized models in the AURIX family."""
    ORIGIN = "aurix-origin-70b"       # Master reasoning & system architecture
    NOVA = "aurix-nova-7b"           # Ultra-fast real-time inference
    QUANTA = "aurix-quanta-32b"       # Formal math, logic & causal reasoning
    SPECTRA = "aurix-spectra-multimodal" # Vision, UI grounding & screen reasoning
    VECTOR = "aurix-vector-code-32b"  # Deep programming, AST transforms & debugging
    GENESIS = "aurix-genesis-14b"     # Dynamic agent synthesis & prompt compiling
    SYNAPSE = "aurix-synapse-8b"      # Swarm coordination & consensus routing
    ENTROPY = "aurix-entropy-32b"     # Scientific research & hypothesis formulation
    EPOCH = "aurix-epoch-longctx-14b" # Long-context episodic memory & history
    APEX = "aurix-apex-frontier"      # Frontier master generalist model


@dataclass
class ModelDNA:
    """Architectural capabilities, parameters, and operational characteristics of a model."""
    model_id: AurixModelId
    display_name: str
    parameter_scale: str
    context_window_tokens: int
    primary_specialization: str
    capabilities: List[ModelCapability]
    latency_profile_ms: float
    quantization_formats: List[str] = field(default_factory=lambda: ["FP16", "INT8", "INT4_AWQ"])
    is_active: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "model_id": self.model_id.value,
            "display_name": self.display_name,
            "parameter_scale": self.parameter_scale,
            "context_window_tokens": self.context_window_tokens,
            "primary_specialization": self.primary_specialization,
            "capabilities": [c.value for c in self.capabilities],
            "latency_profile_ms": self.latency_profile_ms,
            "quantization_formats": self.quantization_formats,
            "is_active": self.is_active,
        }


class AurixModelRegistry:
    """Registry indexing all models in the AURIX Model Family with capability lookup."""

    def __init__(self):
        self._models: Dict[AurixModelId, ModelDNA] = {}
        self._init_family()

    def _init_family(self) -> None:
        """Initializes the standard 10-model specialized family."""
        family = [
            ModelDNA(
                model_id=AurixModelId.ORIGIN,
                display_name="AURIX ORIGIN",
                parameter_scale="70B",
                context_window_tokens=128000,
                primary_specialization="Foundational Master Reasoning & Architecture",
                capabilities=[ModelCapability.REASONING, ModelCapability.SAFETY],
                latency_profile_ms=180.0,
            ),
            ModelDNA(
                model_id=AurixModelId.NOVA,
                display_name="AURIX NOVA",
                parameter_scale="7B",
                context_window_tokens=32768,
                primary_specialization="Ultra-Fast Real-Time Edge Inference",
                capabilities=[ModelCapability.FAST_INFERENCE],
                latency_profile_ms=12.5,
            ),
            ModelDNA(
                model_id=AurixModelId.QUANTA,
                display_name="AURIX QUANTA",
                parameter_scale="32B",
                context_window_tokens=65536,
                primary_specialization="Mathematical, Formal Verification & Causal Logic",
                capabilities=[ModelCapability.REASONING],
                latency_profile_ms=95.0,
            ),
            ModelDNA(
                model_id=AurixModelId.SPECTRA,
                display_name="AURIX SPECTRA",
                parameter_scale="32B-Vision",
                context_window_tokens=65536,
                primary_specialization="Multimodal Vision, UI Coordinates & Screen Reasoning",
                capabilities=[ModelCapability.VISION, ModelCapability.REASONING],
                latency_profile_ms=110.0,
            ),
            ModelDNA(
                model_id=AurixModelId.VECTOR,
                display_name="AURIX VECTOR",
                parameter_scale="32B",
                context_window_tokens=65536,
                primary_specialization="Deep Code Synthesis, AST Transforms & Bug Remediation",
                capabilities=[ModelCapability.CODE_GENERATION, ModelCapability.REASONING],
                latency_profile_ms=85.0,
            ),
            ModelDNA(
                model_id=AurixModelId.GENESIS,
                display_name="AURIX GENESIS",
                parameter_scale="14B",
                context_window_tokens=32768,
                primary_specialization="Dynamic Agent Synthesis & Role Prompt Compilation",
                capabilities=[ModelCapability.REASONING],
                latency_profile_ms=45.0,
            ),
            ModelDNA(
                model_id=AurixModelId.SYNAPSE,
                display_name="AURIX SYNAPSE",
                parameter_scale="8B",
                context_window_tokens=32768,
                primary_specialization="Multi-Agent Swarm Consensus & Network Routing",
                capabilities=[ModelCapability.FAST_INFERENCE],
                latency_profile_ms=18.0,
            ),
            ModelDNA(
                model_id=AurixModelId.ENTROPY,
                display_name="AURIX ENTROPY",
                parameter_scale="32B",
                context_window_tokens=128000,
                primary_specialization="Scientific Literature Review & Hypothesis Generation",
                capabilities=[ModelCapability.REASONING],
                latency_profile_ms=105.0,
            ),
            ModelDNA(
                model_id=AurixModelId.EPOCH,
                display_name="AURIX EPOCH",
                parameter_scale="14B",
                context_window_tokens=1000000, # 1 Million token context
                primary_specialization="Long-Context Episodic Memory Compression & Recall",
                capabilities=[ModelCapability.REASONING, ModelCapability.FAST_INFERENCE],
                latency_profile_ms=75.0,
            ),
            ModelDNA(
                model_id=AurixModelId.APEX,
                display_name="AURIX APEX (Frontier)",
                parameter_scale="Frontier-Ensemble",
                context_window_tokens=256000,
                primary_specialization="Master Frontier Generalist Cognition & Orchestration",
                capabilities=[
                    ModelCapability.REASONING,
                    ModelCapability.CODE_GENERATION,
                    ModelCapability.FAST_INFERENCE,
                    ModelCapability.VISION,
                    ModelCapability.SAFETY,
                ],
                latency_profile_ms=220.0,
            ),
        ]
        for m in family:
            self._models[m.model_id] = m

    def get_model(self, model_id: AurixModelId) -> Optional[ModelDNA]:
        """Retrieves profile for a model id."""
        return self._models.get(model_id)

    def list_models(self) -> List[ModelDNA]:
        """Returns all models in the family."""
        return list(self._models.values())

    def find_by_capability(self, capability: ModelCapability) -> List[ModelDNA]:
        """Finds all models that support a given capability."""
        return [m for m in self._models.values() if capability in m.capabilities and m.is_active]
