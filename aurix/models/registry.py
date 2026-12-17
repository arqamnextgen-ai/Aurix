"""AURIX Unified Model Family, Generation, Capability & Lifecycle Registry.

Organizes the entire AURIX model architecture across:
  MODEL FAMILY -> MODEL GENERATION -> MODEL VARIANT -> CAPABILITY MANIFEST -> ENTITLEMENTS

Covers all 11 core AURIX model families:
- AURIX ORIGIN      : General-purpose intelligence, default entry point
- AURIX NOVA        : Ultra-fast low-latency real-time inference
- AURIX QUANTA      : Formal mathematics, logic, causal inference & verification
- AURIX SPECTRA     : Vision, multimodal UI screen reasoning & diagrams
- AURIX VECTOR      : Software engineering, AST transforms, autonomous coding & debugging
- AURIX GENESIS     : Dynamic agent factory, role prompt compilation & workflow synthesis
- AURIX SYNAPSE     : Multi-agent swarm consensus, coordination & network routing
- AURIX ENTROPY     : Complex-system analysis, scientific discovery & hypothesis formulation
- AURIX EPOCH       : Major ecosystem generation & long-context episodic memory
- AURIX APEX        : Frontier orchestrator, general cognitive master & synthesis
- AURIX NEUROLEARN  : Data-efficient meta-learning, retrieval improvement & adaptation engine
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import logging
import uuid

logger = logging.getLogger("aurix.models.registry")


class ModelFamily(str, Enum):
    ORIGIN = "ORIGIN"
    NOVA = "NOVA"
    QUANTA = "QUANTA"
    SPECTRA = "SPECTRA"
    VECTOR = "VECTOR"
    GENESIS = "GENESIS"
    SYNAPSE = "SYNAPSE"
    ENTROPY = "ENTROPY"
    EPOCH = "EPOCH"
    APEX = "APEX"
    NEUROLEARN = "NEUROLEARN"


class ReleaseStatus(str, Enum):
    RESEARCH = "RESEARCH"
    EXPERIMENTAL = "EXPERIMENTAL"
    INTERNAL_TESTING = "INTERNAL_TESTING"
    PRIVATE_PREVIEW = "PRIVATE_PREVIEW"
    PUBLIC_PREVIEW = "PUBLIC_PREVIEW"
    STABLE = "STABLE"
    DEPRECATED = "DEPRECATED"
    RETIRED = "RETIRED"


class ModelCapability(str, Enum):
    CHAT = "chat"
    REASONING = "reasoning"
    MATH_LOGIC = "math_logic"
    CODE_GENERATION = "code_generation"
    CODE_DEBUGGING = "code_debugging"
    VISION = "vision"
    AUDIO_UNDERSTANDING = "audio_understanding"
    IMAGE_GENERATION = "image_generation"
    VIDEO_GENERATION = "video_generation"
    AUDIO_GENERATION = "audio_generation"
    DOCUMENT_GENERATION = "document_generation"
    SIMULATION_3D = "simulation_3d"
    ROBOTICS = "robotics"
    DYNAMIC_AGENTS = "dynamic_agents"
    SWARM_CONSENSUS = "swarm_consensus"
    SCIENTIFIC_RESEARCH = "scientific_research"
    LONG_CONTEXT = "long_context"
    FRONTIER_ORCHESTRATION = "frontier_orchestration"
    BIO_LINGUA = "bio_lingua"
    FAST_INFERENCE = "fast_inference"
    SAFETY_FILTERING = "safety_filtering"
    OFFLINE_ADAPTATION = "offline_adaptation"


class SubscriptionTier(str, Enum):
    FREE = "free"
    PLUS = "plus"
    PRO = "pro"
    ULTRA = "ultra"
    ULTRA_PRO = "ultra_pro"
    ENTERPRISE = "enterprise"
    EDUCATION = "education"
    STUDENT = "student"
    DEVELOPER = "developer"
    DEVELOPER_API = "developer_api"
    RESEARCH_LAB = "research_lab"


@dataclass
class ModelLimits:
    max_context_tokens: int
    max_output_tokens: int
    rate_limit_rpm: int = 60
    daily_token_quota: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ModelManifest:
    model_id: str
    family: ModelFamily
    generation: str
    variant: str
    display_name: str
    tagline: str
    description: str
    release_status: ReleaseStatus
    provider_type: str  # "aurix_local", "aurix_cluster", "gemini_api", "openai_api", "hybrid"
    capabilities: List[ModelCapability]
    input_modalities: List[str]  # ["text", "image", "audio", "video", "code"]
    output_modalities: List[str] # ["text", "code", "artifacts", "audio", "image"]
    tool_support: List[str]
    allowed_subscription_tiers: List[SubscriptionTier]
    requires_external_provider: bool
    availability: str  # "available", "upgrade_required", "experimental", "disabled"
    limits: ModelLimits
    pricing_tier: str
    parameter_scale: str
    latency_profile_ms: float
    milestone_id: str  # Preserves milestone mapping (e.g. "M1", "M35", "M44", "M49")
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    evaluation_summary: Dict[str, Any] = field(default_factory=dict)
    rollback_target: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        res = asdict(self)
        res["family"] = self.family.value
        res["release_status"] = self.release_status.value
        res["capabilities"] = [c.value for c in self.capabilities]
        res["allowed_subscription_tiers"] = [t.value for t in self.allowed_subscription_tiers]
        return res


class UnifiedModelRegistry:
    """Central registry and lifecycle engine for all AURIX model families and generations."""

    def __init__(self) -> None:
        self._registry: Dict[str, ModelManifest] = {}
        self._history: Dict[str, List[Dict[str, Any]]] = {}
        self._init_core_registry()

    def _init_core_registry(self) -> None:
        """Initializes all verified and staged AURIX Model Families across generations."""

        manifests = [
            # 1. AURIX ORIGIN - General Purpose Intelligence & Entry Point
            ModelManifest(
                model_id="aurix.origin.1.0",
                family=ModelFamily.ORIGIN,
                generation="1.0",
                variant="Balanced",
                display_name="AURIX ORIGIN 1.0",
                tagline="Everyday Conversational AI & Architecture Foundation",
                description="Default intelligence engine for natural conversation, general Q&A, writing, file reading, and productivity. Runs completely offline or with local acceleration.",
                release_status=ReleaseStatus.STABLE,
                provider_type="aurix_local",
                capabilities=[
                    ModelCapability.CHAT,
                    ModelCapability.REASONING,
                    ModelCapability.DOCUMENT_GENERATION,
                    ModelCapability.SAFETY_FILTERING,
                ],
                input_modalities=["text", "documents"],
                output_modalities=["text", "artifacts"],
                tool_support=["file_read", "artifact_gen", "web_search", "calculator"],
                allowed_subscription_tiers=[
                    SubscriptionTier.FREE,
                    SubscriptionTier.PLUS,
                    SubscriptionTier.PRO,
                    SubscriptionTier.ULTRA,
                    SubscriptionTier.ULTRA_PRO,
                    SubscriptionTier.ENTERPRISE,
                    SubscriptionTier.DEVELOPER_API,
                    SubscriptionTier.RESEARCH_LAB,
                ],
                requires_external_provider=False,
                availability="available",
                limits=ModelLimits(max_context_tokens=128000, max_output_tokens=4096, rate_limit_rpm=60),
                pricing_tier="included",
                parameter_scale="70B",
                latency_profile_ms=120.0,
                milestone_id="M0",
                evaluation_summary={"benchmark": "MMLU-Pro 78.4%", "naturalness_rating": "4.9/5"},
            ),
            ModelManifest(
                model_id="aurix.origin.2.0",
                family=ModelFamily.ORIGIN,
                generation="2.0",
                variant="Expanded Context",
                display_name="AURIX ORIGIN 2.0 (Preview)",
                tagline="High-Throughput Conversational Master with Long Context",
                description="Next-generation Origin architecture featuring extended context reasoning, enhanced memory retrieval, and multilingual dialogue fluency.",
                release_status=ReleaseStatus.PUBLIC_PREVIEW,
                provider_type="aurix_local",
                capabilities=[
                    ModelCapability.CHAT,
                    ModelCapability.REASONING,
                    ModelCapability.LONG_CONTEXT,
                    ModelCapability.DOCUMENT_GENERATION,
                ],
                input_modalities=["text", "documents", "audio"],
                output_modalities=["text", "artifacts"],
                tool_support=["file_read", "artifact_gen", "web_search"],
                allowed_subscription_tiers=[
                    SubscriptionTier.PLUS,
                    SubscriptionTier.PRO,
                    SubscriptionTier.ULTRA,
                    SubscriptionTier.ULTRA_PRO,
                    SubscriptionTier.ENTERPRISE,
                ],
                requires_external_provider=False,
                availability="available",
                limits=ModelLimits(max_context_tokens=256000, max_output_tokens=8192, rate_limit_rpm=90),
                pricing_tier="plus_pro",
                parameter_scale="70B-v2",
                latency_profile_ms=135.0,
                milestone_id="M5",
                rollback_target="aurix.origin.1.0",
            ),

            # 2. AURIX NOVA - Ultra-Fast Low Latency Edge
            ModelManifest(
                model_id="aurix.nova.1.0",
                family=ModelFamily.NOVA,
                generation="1.0",
                variant="Fast",
                display_name="AURIX NOVA 1.0",
                tagline="Sub-15ms Real-Time Edge Inference Engine",
                description="Engineered for real-time streaming, instant autocomplete, low-latency voice, and rapid edge processing.",
                release_status=ReleaseStatus.STABLE,
                provider_type="aurix_local",
                capabilities=[
                    ModelCapability.CHAT,
                    ModelCapability.FAST_INFERENCE,
                    ModelCapability.SAFETY_FILTERING,
                ],
                input_modalities=["text", "audio_streaming"],
                output_modalities=["text"],
                tool_support=["quick_search", "speech_vad"],
                allowed_subscription_tiers=[
                    SubscriptionTier.PLUS,
                    SubscriptionTier.PRO,
                    SubscriptionTier.ULTRA,
                    SubscriptionTier.ULTRA_PRO,
                    SubscriptionTier.ENTERPRISE,
                    SubscriptionTier.DEVELOPER_API,
                ],
                requires_external_provider=False,
                availability="available",
                limits=ModelLimits(max_context_tokens=32768, max_output_tokens=2048, rate_limit_rpm=180),
                pricing_tier="plus",
                parameter_scale="7B",
                latency_profile_ms=12.5,
                milestone_id="M12",
            ),

            # 3. AURIX QUANTA - Mathematical & Formal Logic Reasoning
            ModelManifest(
                model_id="aurix.quanta.1.0",
                family=ModelFamily.QUANTA,
                generation="1.0",
                variant="Reasoning",
                display_name="AURIX QUANTA 1.0",
                tagline="Formal Mathematics, Causal Inference & Constraint Solving",
                description="Specialized in multi-step deductive proofs, scientific equations, constraint verification, and formal algorithmic reasoning.",
                release_status=ReleaseStatus.STABLE,
                provider_type="aurix_cluster",
                capabilities=[
                    ModelCapability.REASONING,
                    ModelCapability.MATH_LOGIC,
                    ModelCapability.SCIENTIFIC_RESEARCH,
                ],
                input_modalities=["text", "latex", "symbolic_tables"],
                output_modalities=["text", "latex_proofs", "code"],
                tool_support=["sym_solver", "lean4_verifier", "matrix_compute"],
                allowed_subscription_tiers=[
                    SubscriptionTier.PRO,
                    SubscriptionTier.ULTRA,
                    SubscriptionTier.ULTRA_PRO,
                    SubscriptionTier.ENTERPRISE,
                    SubscriptionTier.RESEARCH_LAB,
                ],
                requires_external_provider=False,
                availability="available",
                limits=ModelLimits(max_context_tokens=65536, max_output_tokens=8192, rate_limit_rpm=40),
                pricing_tier="pro",
                parameter_scale="32B",
                latency_profile_ms=95.0,
                milestone_id="M37",
            ),

            # 4. AURIX SPECTRA - Multimodal Vision & Diagrammatic Intelligence
            ModelManifest(
                model_id="aurix.spectra.1.0",
                family=ModelFamily.SPECTRA,
                generation="1.0",
                variant="Multimodal Vision",
                display_name="AURIX SPECTRA 1.0",
                tagline="High-Resolution Screen Grounding, Visual Diagrams & Charts",
                description="Understands complex charts, technical blueprints, UI screenshots with coordinate grounding, and multi-frame visual feeds.",
                release_status=ReleaseStatus.STABLE,
                provider_type="aurix_cluster",
                capabilities=[
                    ModelCapability.VISION,
                    ModelCapability.AUDIO_UNDERSTANDING,
                    ModelCapability.REASONING,
                ],
                input_modalities=["image", "video_frames", "pdf_render", "text"],
                output_modalities=["text", "bounding_boxes", "diagram_json"],
                tool_support=["ocr_engine", "screen_grounding", "chart_parser"],
                allowed_subscription_tiers=[
                    SubscriptionTier.PRO,
                    SubscriptionTier.ULTRA,
                    SubscriptionTier.ULTRA_PRO,
                    SubscriptionTier.ENTERPRISE,
                ],
                requires_external_provider=False,
                availability="available",
                limits=ModelLimits(max_context_tokens=65536, max_output_tokens=4096, rate_limit_rpm=45),
                pricing_tier="pro",
                parameter_scale="32B-Vision",
                latency_profile_ms=110.0,
                milestone_id="M18",
            ),

            # 5. AURIX VECTOR - Coding & Software Engineering Master
            ModelManifest(
                model_id="aurix.vector.1.0",
                family=ModelFamily.VECTOR,
                generation="1.0",
                variant="Coding",
                display_name="AURIX VECTOR 1.0",
                tagline="Autonomous Software Engineering, AST Transforms & Multi-File Editing",
                description="Designed for full-stack software development, repository inspection, AST refactoring, automated unit test generation, and bug remediation.",
                release_status=ReleaseStatus.STABLE,
                provider_type="aurix_local",
                capabilities=[
                    ModelCapability.CODE_GENERATION,
                    ModelCapability.CODE_DEBUGGING,
                    ModelCapability.REASONING,
                    ModelCapability.DOCUMENT_GENERATION,
                ],
                input_modalities=["text", "code", "git_diffs"],
                output_modalities=["code", "text", "git_patches"],
                tool_support=["git_cli", "sandbox_exec", "ast_parser", "linter_run"],
                allowed_subscription_tiers=[
                    SubscriptionTier.PRO,
                    SubscriptionTier.ULTRA,
                    SubscriptionTier.ULTRA_PRO,
                    SubscriptionTier.ENTERPRISE,
                    SubscriptionTier.DEVELOPER_API,
                ],
                requires_external_provider=False,
                availability="available",
                limits=ModelLimits(max_context_tokens=65536, max_output_tokens=8192, rate_limit_rpm=50),
                pricing_tier="pro",
                parameter_scale="32B",
                latency_profile_ms=85.0,
                milestone_id="M1",
            ),

            # 6. AURIX GENESIS - Dynamic Agent Factory & Workflow Synthesis
            ModelManifest(
                model_id="aurix.genesis.1.0",
                family=ModelFamily.GENESIS,
                generation="1.0",
                variant="Agentic",
                display_name="AURIX GENESIS 1.0",
                tagline="Dynamic Agent Generation & Autonomous Prompt Compilation",
                description="Constructs dynamic task DAGs, synthesizes specialized agent system prompts, configures tool bindings, and enforces execution governance.",
                release_status=ReleaseStatus.STABLE,
                provider_type="aurix_cluster",
                capabilities=[
                    ModelCapability.DYNAMIC_AGENTS,
                    ModelCapability.REASONING,
                    ModelCapability.SAFETY_FILTERING,
                ],
                input_modalities=["text", "task_specs"],
                output_modalities=["agent_dag_json", "text"],
                tool_support=["agent_factory", "sandbox_env", "credential_vault"],
                allowed_subscription_tiers=[
                    SubscriptionTier.PRO,
                    SubscriptionTier.ULTRA,
                    SubscriptionTier.ULTRA_PRO,
                    SubscriptionTier.ENTERPRISE,
                ],
                requires_external_provider=False,
                availability="available",
                limits=ModelLimits(max_context_tokens=32768, max_output_tokens=4096, rate_limit_rpm=40),
                pricing_tier="pro",
                parameter_scale="14B",
                latency_profile_ms=45.0,
                milestone_id="M24",
            ),

            # 7. AURIX SYNAPSE - Multi-Agent Swarm Orchestration
            ModelManifest(
                model_id="aurix.synapse.1.0",
                family=ModelFamily.SYNAPSE,
                generation="1.0",
                variant="Swarm Consensus",
                display_name="AURIX SYNAPSE 1.0",
                tagline="Planetary Swarm Consensus, Cross-Agent Routing & Coordination",
                description="Coordinates multi-agent workflows, verifies Byzantine consensus across subagents, resolves task deadlocks, and routes inter-agent messages.",
                release_status=ReleaseStatus.STABLE,
                provider_type="aurix_cluster",
                capabilities=[
                    ModelCapability.SWARM_CONSENSUS,
                    ModelCapability.FAST_INFERENCE,
                    ModelCapability.REASONING,
                ],
                input_modalities=["swarm_telemetry", "text"],
                output_modalities=["consensus_decision", "routing_table"],
                tool_support=["swarm_bus", "p2p_channel", "raft_protocol"],
                allowed_subscription_tiers=[
                    SubscriptionTier.ULTRA,
                    SubscriptionTier.ULTRA_PRO,
                    SubscriptionTier.ENTERPRISE,
                ],
                requires_external_provider=False,
                availability="available",
                limits=ModelLimits(max_context_tokens=32768, max_output_tokens=4096, rate_limit_rpm=80),
                pricing_tier="ultra",
                parameter_scale="8B",
                latency_profile_ms=18.0,
                milestone_id="M47",
            ),

            # 8. AURIX ENTROPY - Scientific Research & Complex Systems
            ModelManifest(
                model_id="aurix.entropy.1.0",
                family=ModelFamily.ENTROPY,
                generation="1.0",
                variant="Scientific Research",
                display_name="AURIX ENTROPY 1.0",
                tagline="Scientific Literature Synthesis, Simulation Planning & Discovery",
                description="Deep literature meta-analysis, hypothesis generation, simulation experimentation, and cross-domain scientific paper synthesis.",
                release_status=ReleaseStatus.STABLE,
                provider_type="aurix_cluster",
                capabilities=[
                    ModelCapability.SCIENTIFIC_RESEARCH,
                    ModelCapability.REASONING,
                    ModelCapability.SIMULATION_3D,
                ],
                input_modalities=["text", "arxiv_papers", "pdb_structures", "csv_data"],
                output_modalities=["scientific_report", "text", "hypothesis_dag"],
                tool_support=["arxiv_search", "scilab_engine", "simulation_runner"],
                allowed_subscription_tiers=[
                    SubscriptionTier.ULTRA,
                    SubscriptionTier.ULTRA_PRO,
                    SubscriptionTier.ENTERPRISE,
                    SubscriptionTier.RESEARCH_LAB,
                ],
                requires_external_provider=False,
                availability="available",
                limits=ModelLimits(max_context_tokens=128000, max_output_tokens=8192, rate_limit_rpm=30),
                pricing_tier="ultra",
                parameter_scale="32B",
                latency_profile_ms=105.0,
                milestone_id="M42",
            ),

            # 9. AURIX EPOCH - 1M Token Context & Episodic Memory Compression
            ModelManifest(
                model_id="aurix.epoch.1.0",
                family=ModelFamily.EPOCH,
                generation="1.0",
                variant="Ultra Long Context",
                display_name="AURIX EPOCH 1.0",
                tagline="1,000,000 Token Context Window & Lifelong Episodic Memory",
                description="Compresses and indexes massive documentation corpuses, enterprise codebases, and lifelong user interaction history without loss of recall precision.",
                release_status=ReleaseStatus.STABLE,
                provider_type="aurix_cluster",
                capabilities=[
                    ModelCapability.LONG_CONTEXT,
                    ModelCapability.REASONING,
                    ModelCapability.FAST_INFERENCE,
                ],
                input_modalities=["text", "full_repositories", "long_books"],
                output_modalities=["text", "structured_summary"],
                tool_support=["vector_db", "rag_retriever", "memory_compressor"],
                allowed_subscription_tiers=[
                    SubscriptionTier.ULTRA,
                    SubscriptionTier.ULTRA_PRO,
                    SubscriptionTier.ENTERPRISE,
                ],
                requires_external_provider=False,
                availability="available",
                limits=ModelLimits(max_context_tokens=1000000, max_output_tokens=8192, rate_limit_rpm=20),
                pricing_tier="ultra",
                parameter_scale="14B-LongCtx",
                latency_profile_ms=75.0,
                milestone_id="M45",
            ),

            # 10. AURIX APEX - Master Frontier Orchestrator
            ModelManifest(
                model_id="aurix.apex.1.0",
                family=ModelFamily.APEX,
                generation="1.0",
                variant="Flagship Ensemble",
                display_name="AURIX APEX 1.0",
                tagline="Flagship Cognitive Master & Multi-Domain Problem Solver",
                description="Flagship multimodal cognitive master combining deep formal reasoning, advanced software synthesis, visual grounding, and high-complexity orchestration.",
                release_status=ReleaseStatus.STABLE,
                provider_type="hybrid",
                capabilities=[
                    ModelCapability.CHAT,
                    ModelCapability.REASONING,
                    ModelCapability.CODE_GENERATION,
                    ModelCapability.VISION,
                    ModelCapability.FRONTIER_ORCHESTRATION,
                    ModelCapability.SAFETY_FILTERING,
                ],
                input_modalities=["text", "code", "image", "audio", "documents"],
                output_modalities=["text", "code", "artifacts", "analysis"],
                tool_support=["full_suite", "sandbox_exec", "device_orchestrator", "git_hub"],
                allowed_subscription_tiers=[
                    SubscriptionTier.ULTRA_PRO,
                    SubscriptionTier.ENTERPRISE,
                ],
                requires_external_provider=False,
                availability="available",
                limits=ModelLimits(max_context_tokens=256000, max_output_tokens=16384, rate_limit_rpm=30),
                pricing_tier="ultra_pro",
                parameter_scale="Frontier-Ensemble",
                latency_profile_ms=220.0,
                milestone_id="M49",
            ),

            # 11. AURIX NEUROLEARN - Meta-Learning & Active Adaptation Engine
            ModelManifest(
                model_id="aurix.neurolearn.1.0",
                family=ModelFamily.NEUROLEARN,
                generation="1.0",
                variant="Research Adapter",
                display_name="AURIX NEUROLEARN 1.0",
                tagline="Data-Efficient Few-Shot Adaptation & Continuous Distillation",
                description="Research-stage continuous learning engine for few-shot prompt adaptation, LoRA weight distillation, feedback consolidation, and anti-catastrophic forgetting.",
                release_status=ReleaseStatus.EXPERIMENTAL,
                provider_type="aurix_cluster",
                capabilities=[
                    ModelCapability.OFFLINE_ADAPTATION,
                    ModelCapability.SCIENTIFIC_RESEARCH,
                    ModelCapability.REASONING,
                ],
                input_modalities=["text", "training_pairs", "evaluation_metrics"],
                output_modalities=["lora_weights", "distillation_logs"],
                tool_support=["distillation_harness", "lora_manager", "forgetting_evaluator"],
                allowed_subscription_tiers=[
                    SubscriptionTier.RESEARCH_LAB,
                    SubscriptionTier.ENTERPRISE,
                ],
                requires_external_provider=False,
                availability="experimental",
                limits=ModelLimits(max_context_tokens=65536, max_output_tokens=4096, rate_limit_rpm=15),
                pricing_tier="research",
                parameter_scale="Research-Harness",
                latency_profile_ms=450.0,
                milestone_id="M44",
            ),
        ]

        for m in manifests:
            self._registry[m.model_id] = m
            self._history[m.model_id] = [{
                "timestamp": m.created_at,
                "action": "REGISTERED",
                "status": m.release_status.value,
                "notes": "Initial verified registry seed"
            }]

    def get_model(self, model_id: str) -> Optional[ModelManifest]:
        """Looks up a model manifest by exact model_id."""
        return self._registry.get(model_id)

    def list_models(
        self,
        tier: Optional[SubscriptionTier] = None,
        family: Optional[ModelFamily] = None,
        status: Optional[ReleaseStatus] = None,
    ) -> List[ModelManifest]:
        """Lists registered models filtered by tier, family, or status."""
        results = list(self._registry.values())
        if tier is not None:
            results = [m for m in results if tier in m.allowed_subscription_tiers]
        if family is not None:
            results = [m for m in results if m.family == family]
        if status is not None:
            results = [m for m in results if m.release_status == status]
        return results

    def register_generation(self, manifest: ModelManifest) -> None:
        """Registers a new model generation with validation."""
        if not manifest.model_id:
            raise ValueError("model_id is required.")
        self._registry[manifest.model_id] = manifest
        if manifest.model_id not in self._history:
            self._history[manifest.model_id] = []
        self._history[manifest.model_id].append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "action": "REGISTER_GENERATION",
            "status": manifest.release_status.value,
            "generation": manifest.generation,
        })
        logger.info("Registered model generation %s (%s)", manifest.model_id, manifest.display_name)

    def update_release_status(
        self,
        model_id: str,
        new_status: ReleaseStatus,
        reason: str = "Admin lifecycle update",
    ) -> ModelManifest:
        """Updates release status (e.g. promoting EXPERIMENTAL -> STABLE or DEPRECATED)."""
        manifest = self.get_model(model_id)
        if not manifest:
            raise KeyError(f"Model ID '{model_id}' not found.")
        
        old_status = manifest.release_status
        manifest.release_status = new_status
        if new_status == ReleaseStatus.DEPRECATED or new_status == ReleaseStatus.RETIRED:
            manifest.availability = "deprecated"
        elif new_status == ReleaseStatus.STABLE:
            manifest.availability = "available"

        self._history[model_id].append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "action": "STATUS_TRANSITION",
            "from_status": old_status.value,
            "to_status": new_status.value,
            "reason": reason,
        })
        logger.info("Transitioned %s status from %s to %s", model_id, old_status.value, new_status.value)
        return manifest

    def rollback(self, model_id: str, rollback_reason: str = "Admin requested rollback") -> Optional[ModelManifest]:
        """Rolls back a model to its registered fallback target if defined."""
        manifest = self.get_model(model_id)
        if not manifest:
            raise KeyError(f"Model ID '{model_id}' not found.")
        
        target_id = manifest.rollback_target
        if not target_id or target_id not in self._registry:
            logger.warning("No valid rollback target configured for %s", model_id)
            return None
        
        target = self._registry[target_id]
        manifest.release_status = ReleaseStatus.DEPRECATED
        manifest.availability = "deprecated"
        
        self._history[model_id].append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "action": "ROLLBACK_INITIATED",
            "reverted_to": target_id,
            "reason": rollback_reason,
        })
        logger.warning("Rolled back %s to %s. Reason: %s", model_id, target_id, rollback_reason)
        return target

    def get_lifecycle_history(self, model_id: str) -> List[Dict[str, Any]]:
        """Returns the audit trail for a model generation."""
        return self._history.get(model_id, [])

    def export_catalog_json(self) -> List[Dict[str, Any]]:
        """Exports all manifests as JSON-compatible dicts."""
        return [m.to_dict() for m in self._registry.values()]


# Global singleton instance
global_model_registry = UnifiedModelRegistry()
