"""Dynamic Low-Rank Adaptation (LoRA) Adapter Switching Framework.

Enables zero-downtime hot-swapping and mounting of specialized LoRA weight adapters
onto base AURIX foundation models at runtime.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid

from aurix.models.family import AurixModelId


@dataclass
class LoRAAdapter:
    """A pluggable Low-Rank Adaptation (LoRA) parameter adapter."""
    adapter_id: str
    name: str
    target_model_id: AurixModelId
    rank_r: int = 16
    alpha: float = 32.0
    target_modules: List[str] = field(default_factory=lambda: ["q_proj", "v_proj", "k_proj", "o_proj"])
    weights_hash: str = "sha256-mock-weights"
    is_mounted: bool = False
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @property
    def scaling_factor(self) -> float:
        """Returns the LoRA scaling coefficient alpha / r."""
        return self.alpha / self.rank_r if self.rank_r > 0 else 1.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "adapter_id": self.adapter_id,
            "name": self.name,
            "target_model_id": self.target_model_id.value,
            "rank_r": self.rank_r,
            "alpha": self.alpha,
            "scaling_factor": round(self.scaling_factor, 3),
            "target_modules": self.target_modules,
            "weights_hash": self.weights_hash,
            "is_mounted": self.is_mounted,
            "created_at": self.created_at,
        }


class LoRAAdapterManager:
    """Manages adapter catalog and active mounting across AURIX models."""

    def __init__(self):
        self._adapters: Dict[str, LoRAAdapter] = {}
        self._mounted_adapters: Dict[AurixModelId, str] = {}  # target_model_id -> adapter_id
        self._init_default_adapters()

    def _init_default_adapters(self) -> None:
        """Pre-registers domain-specific LoRA adapters."""
        defaults = [
            LoRAAdapter(
                adapter_id="lora-sec-remediation",
                name="Zero-Trust Security & Vulnerability Patching",
                target_model_id=AurixModelId.VECTOR,
                rank_r=32,
                alpha=64.0,
                weights_hash="sha256-sec-98fa203b",
            ),
            LoRAAdapter(
                adapter_id="lora-rob-kinematics",
                name="Robotics Forward & Inverse Kinematics",
                target_model_id=AurixModelId.QUANTA,
                rank_r=16,
                alpha=32.0,
                weights_hash="sha256-kin-44bc0192",
            ),
            LoRAAdapter(
                adapter_id="lora-sci-bioinformatics",
                name="Bioinformatics & Molecular Modeling",
                target_model_id=AurixModelId.ENTROPY,
                rank_r=64,
                alpha=128.0,
                weights_hash="sha256-bio-71af9800",
            ),
        ]
        for a in defaults:
            self._adapters[a.adapter_id] = a

    def register_adapter(
        self,
        name: str,
        target_model_id: AurixModelId,
        rank_r: int = 16,
        alpha: float = 32.0,
        target_modules: Optional[List[str]] = None,
        weights_hash: Optional[str] = None,
    ) -> LoRAAdapter:
        """Registers a newly trained or imported LoRA adapter."""
        adapter_id = f"lora-{uuid.uuid4().hex[:8]}"
        adapter = LoRAAdapter(
            adapter_id=adapter_id,
            name=name,
            target_model_id=target_model_id,
            rank_r=rank_r,
            alpha=alpha,
            target_modules=target_modules or ["q_proj", "v_proj"],
            weights_hash=weights_hash or f"sha256-{uuid.uuid4().hex[:12]}",
        )
        self._adapters[adapter_id] = adapter
        return adapter

    def mount_adapter(self, adapter_id: str) -> tuple[bool, str]:
        """Mounts/attaches an adapter onto its target base model."""
        adapter = self._adapters.get(adapter_id)
        if not adapter:
            return False, f"Adapter '{adapter_id}' not found."

        target_model = adapter.target_model_id
        # Detach previous adapter on that model if any
        prev_id = self._mounted_adapters.get(target_model)
        if prev_id and prev_id in self._adapters:
            self._adapters[prev_id].is_mounted = False

        self._mounted_adapters[target_model] = adapter_id
        adapter.is_mounted = True
        return True, f"Successfully mounted LoRA adapter '{adapter.name}' to model '{target_model.value}'."

    def detach_adapter(self, target_model_id: AurixModelId) -> tuple[bool, str]:
        """Detaches any mounted adapter from a target base model."""
        adapter_id = self._mounted_adapters.pop(target_model_id, None)
        if not adapter_id or adapter_id not in self._adapters:
            return False, f"No active LoRA adapter mounted on '{target_model_id.value}'."

        self._adapters[adapter_id].is_mounted = False
        return True, f"Detached adapter '{adapter_id}' from '{target_model_id.value}'."

    def get_mounted_adapter(self, target_model_id: AurixModelId) -> Optional[LoRAAdapter]:
        """Returns the currently active adapter on a model."""
        adapter_id = self._mounted_adapters.get(target_model_id)
        return self._adapters.get(adapter_id) if adapter_id else None

    def list_adapters(self, target_model_id: Optional[AurixModelId] = None) -> List[LoRAAdapter]:
        """Lists all registered adapters, optionally filtered by target model."""
        if target_model_id:
            return [a for a in self._adapters.values() if a.target_model_id == target_model_id]
        return list(self._adapters.values())
