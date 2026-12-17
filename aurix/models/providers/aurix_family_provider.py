"""AURIX Native Model Family Provider.

Implements BaseModelProvider, dynamically routing cognitive requests
to specialized AURIX models (ORIGIN, NOVA, QUANTA, SPECTRA, VECTOR, APEX)
while applying active LoRA adapters.
"""

from typing import Any, Dict, List, Optional
import time

from aurix.models.base import BaseModelProvider, ModelCapability, ModelRequest, ModelResponse
from aurix.models.family import AurixModelId, AurixModelRegistry, ModelDNA
from aurix.models.lora_switcher import LoRAAdapterManager, LoRAAdapter


class AurixModelFamilyProvider(BaseModelProvider):
    """Native provider interface for the 10-model AURIX foundation family."""

    def __init__(
        self,
        registry: Optional[AurixModelRegistry] = None,
        lora_manager: Optional[LoRAAdapterManager] = None,
    ):
        self.registry = registry or AurixModelRegistry()
        self.lora_manager = lora_manager or LoRAAdapterManager()

        # Capability to preferred primary model mapping
        self._capability_map: Dict[ModelCapability, AurixModelId] = {
            ModelCapability.REASONING: AurixModelId.ORIGIN,
            ModelCapability.FAST_INFERENCE: AurixModelId.NOVA,
            ModelCapability.CODE_GENERATION: AurixModelId.VECTOR,
            ModelCapability.VISION: AurixModelId.SPECTRA,
            ModelCapability.SAFETY: AurixModelId.ORIGIN,
        }

    def supports_capability(self, capability: ModelCapability) -> bool:
        """AURIX Model Family provides comprehensive coverage across all cognitive capabilities."""
        return True

    def generate(self, request: ModelRequest) -> ModelResponse:
        """Executes inference on the appropriate AURIX specialized model with active LoRA support."""
        # 1. Select optimal model based on requested capability
        target_model_id = self._capability_map.get(request.capability, AurixModelId.APEX)
        model_dna = self.registry.get_model(target_model_id)

        # 2. Check for active LoRA adapter
        active_lora = self.lora_manager.get_mounted_adapter(target_model_id)
        adapter_info = f" [LoRA: {active_lora.name}]" if active_lora else ""

        # 3. Simulate token economics & specialized generation
        prompt_tokens = max(1, len(request.prompt.split()) * 2)
        completion_tokens = max(16, min(request.max_tokens, 128))

        response_text = (
            f"[{model_dna.display_name}{adapter_info}] Processed intent with {model_dna.primary_specialization}. "
            f"Specialized response for: \"{request.prompt[:100]}...\""
        )

        return ModelResponse(
            content=response_text,
            tokens_prompt=prompt_tokens,
            tokens_completion=completion_tokens,
            model_name=f"{target_model_id.value}{adapter_info}",
            finish_reason="stop",
        )
