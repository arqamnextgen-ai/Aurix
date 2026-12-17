"""Model Router - Dynamic Capability-Based Routing, Auto Mode, and Usage Tracking."""

import logging
from typing import Dict, Optional, List, Tuple, Any
from aurix.models.base import BaseModelProvider, ModelCapability, ModelRequest, ModelResponse
from aurix.models.registry import (
    ModelFamily,
    SubscriptionTier,
    global_model_registry,
)

logger = logging.getLogger("aurix.models.router")


class ModelRouter:
    """Routes requests to the optimal foundation model based on required capability and user entitlements."""

    def __init__(self) -> None:
        self._providers: Dict[str, BaseModelProvider] = {}
        self._capability_routes: Dict[ModelCapability, str] = {}
        self.total_prompt_tokens: int = 0
        self.total_completion_tokens: int = 0

    def register_provider(self, name: str, provider: BaseModelProvider) -> None:
        """Registers a model provider."""
        self._providers[name] = provider
        logger.info("Registered model provider: %s", name)

    def get_provider(self, name: str) -> Optional[BaseModelProvider]:
        """Returns a registered model provider by name if present."""
        return self._providers.get(name)

    def list_providers(self) -> List[str]:
        """Returns list of all registered provider names."""
        return list(self._providers.keys())

    def set_route(self, capability: ModelCapability, provider_name: str) -> None:
        """Assigns a provider as the default handler for a capability."""
        if provider_name not in self._providers:
            raise KeyError(f"Provider '{provider_name}' is not registered.")
        self._capability_routes[capability] = provider_name
        logger.info("Routed capability %s to provider '%s'", capability.value, provider_name)

    def auto_route_model_id(
        self,
        intent_or_prompt: str,
        detected_capability: Optional[str] = None,
        user_tier: SubscriptionTier = SubscriptionTier.FREE,
    ) -> Tuple[str, str]:
        """Intelligently routes a task to the most capable model generation allowed under user's subscription tier.
        
        Returns:
            Tuple of (selected_model_id, routing_rationale)
        """
        p_lower = intent_or_prompt.lower()

        # Capability detection if not provided
        cap = detected_capability or ""
        if not cap:
            if any(k in p_lower for k in ["code", "function", "class", "def ", "bug", "refactor", "ast", "python", "typescript", "git", "repo"]):
                cap = "code_generation"
            elif any(k in p_lower for k in ["proof", "theorem", "equation", "solve", "matrix", "integral", "formal logic", "constraint"]):
                cap = "math_logic"
            elif any(k in p_lower for k in ["chart", "diagram", "screenshot", "ui coordinate", "bounding box", "image analysis"]):
                cap = "vision"
            elif any(k in p_lower for k in ["swarm", "multi-agent", "byzantine", "consensus", "p2p mesh"]):
                cap = "swarm_consensus"
            elif any(k in p_lower for k in ["arxiv", "hypothesis", "molecular", "simulation experiment", "pdb", "scientific paper"]):
                cap = "scientific_research"
            elif any(k in p_lower for k in ["agent factory", "synthesize agent", "task dag", "workflow generation"]):
                cap = "dynamic_agents"
            elif any(k in p_lower for k in ["1m token", "long context", "entire codebase", "novel", "corpus"]):
                cap = "long_context"
            elif any(k in p_lower for k in ["flagship", "frontier", "deep synthesis", "complex master"]):
                cap = "frontier_orchestration"
            elif any(k in p_lower for k in ["fast", "quick", "instant", "autocomplete"]):
                cap = "fast_inference"
            else:
                cap = "chat"

        is_pro = user_tier in [SubscriptionTier.PRO, SubscriptionTier.ULTRA, SubscriptionTier.ULTRA_PRO, SubscriptionTier.ENTERPRISE]
        is_ultra = user_tier in [SubscriptionTier.ULTRA, SubscriptionTier.ULTRA_PRO, SubscriptionTier.ENTERPRISE]
        is_ultra_pro = user_tier in [SubscriptionTier.ULTRA_PRO, SubscriptionTier.ENTERPRISE]

        # Route matching
        if cap in ["code_generation", "code_debugging"]:
            if is_pro:
                return "aurix.vector.1.0", "Auto-routed to AURIX VECTOR 1.0 (Specialized code synthesis, AST refactoring & debugging)."
            return "aurix.origin.1.0", "Auto-routed to AURIX ORIGIN 1.0 (Standard coding assistance included in current tier)."

        if cap == "math_logic":
            if is_pro:
                return "aurix.quanta.1.0", "Auto-routed to AURIX QUANTA 1.0 (Formal mathematics, constraint solving & deductive proofs)."
            return "aurix.origin.1.0", "Auto-routed to AURIX ORIGIN 1.0 (Standard mathematical reasoning included in current tier)."

        if cap == "vision":
            if is_pro:
                return "aurix.spectra.1.0", "Auto-routed to AURIX SPECTRA 1.0 (Multimodal screen grounding, visual diagrams & charts)."
            return "aurix.origin.1.0", "Auto-routed to AURIX ORIGIN 1.0 (Standard multimodal processing)."

        if cap == "swarm_consensus":
            if is_ultra:
                return "aurix.synapse.1.0", "Auto-routed to AURIX SYNAPSE 1.0 (Planetary swarm consensus & inter-agent coordination)."
            return "aurix.origin.1.0", "Auto-routed to AURIX ORIGIN 1.0 (Single-agent execution)."

        if cap == "scientific_research":
            if is_ultra:
                return "aurix.entropy.1.0", "Auto-routed to AURIX ENTROPY 1.0 (Complex scientific synthesis & hypothesis formulation)."
            return "aurix.origin.1.0", "Auto-routed to AURIX ORIGIN 1.0 (Standard research synthesis)."

        if cap == "long_context":
            if is_ultra:
                return "aurix.epoch.1.0", "Auto-routed to AURIX EPOCH 1.0 (1,000,000 token context window & episodic recall)."
            return "aurix.origin.1.0", "Auto-routed to AURIX ORIGIN 1.0 (Standard 128k context window)."

        if cap == "frontier_orchestration":
            if is_ultra_pro:
                return "aurix.apex.1.0", "Auto-routed to AURIX APEX 1.0 (Flagship cognitive master & frontier orchestration)."
            return "aurix.origin.1.0", "Auto-routed to AURIX ORIGIN 1.0 (General cognitive foundation)."

        if cap == "fast_inference":
            if user_tier != SubscriptionTier.FREE:
                return "aurix.nova.1.0", "Auto-routed to AURIX NOVA 1.0 (Sub-15ms real-time edge inference)."
            return "aurix.origin.1.0", "Auto-routed to AURIX ORIGIN 1.0."

        # Default conversational chat
        if user_tier != SubscriptionTier.FREE:
            return "aurix.origin.2.0", "Auto-routed to AURIX ORIGIN 2.0 (High-throughput expanded context conversation)."
        return "aurix.origin.1.0", "Auto-routed to AURIX ORIGIN 1.0 (Standard balanced conversational foundation)."

    def route(self, request: ModelRequest, preferred_provider: Optional[str] = None) -> ModelResponse:
        """Routes the model request to the appropriate provider."""
        target_name = preferred_provider or self._capability_routes.get(request.capability)

        if not target_name or target_name not in self._providers:
            if not self._providers:
                raise RuntimeError("No model providers registered in ModelRouter.")
            target_name = next(iter(self._providers.keys()))

        provider = self._providers[target_name]
        try:
            response = provider.generate(request)
        except Exception as e:
            logger.warning("Primary provider '%s' failed: %s. Attempting fallback.", target_name, e)
            fallback_provider = self._providers.get("local") or self._providers.get("mock")
            if fallback_provider and fallback_provider != provider:
                response = fallback_provider.generate(request)
            else:
                raise

        self.total_prompt_tokens += response.tokens_prompt
        self.total_completion_tokens += response.tokens_completion

        return response


# Global singleton router instance
global_model_router = ModelRouter()
