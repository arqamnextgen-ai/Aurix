"""AURIX Configurable Subscription, Pricing, and Entitlement Engine.

Enforces server-side authorization so that frontend labels cannot bypass tier restrictions.
Provides transparent pricing in both USD and INR, configurable quotas, and usage accounting.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Set
import logging

from aurix.models.registry import SubscriptionTier, ModelFamily, global_model_registry

logger = logging.getLogger("aurix.subscriptions")


@dataclass
class PlanDetails:
    tier: SubscriptionTier
    name: str
    tagline: str
    monthly_price_usd: float
    monthly_price_inr: float
    annual_discount_pct: int
    daily_message_quota: int
    token_budget_monthly: int
    file_upload_limit_mb: int
    image_generation_quota_monthly: int
    video_generation_quota_monthly: int
    audio_generation_quota_monthly: int
    parallel_tasks_limit: int
    agent_execution_limit: int
    allowed_families: List[str]
    allowed_generations: List[str]
    feature_flags: Dict[str, bool]
    description: str
    plan_id: str = ""
    is_custom_pricing: bool = False
    custom_price_label: str = ""
    currency: str = "USD"
    billing_period: str = "monthly"
    features: List[str] = field(default_factory=list)
    included_usage: str = ""
    usage_reset_period: str = "monthly"
    model_entitlements: str = ""
    agent_entitlements: str = ""
    api_access: str = "Disabled"
    api_rate_limits: str = "N/A"
    storage_allowance: str = "50 MB"
    support_level: str = "Standard"
    availability: str = "Available"
    eligibility_rules: str = ""
    cta_text: str = ""
    cta_action: str = ""

    def to_dict(self) -> Dict[str, Any]:
        res = asdict(self)
        res["tier"] = self.tier.value
        if not self.plan_id:
            res["plan_id"] = f"aurix_{self.tier.value}"
        return res


@dataclass
class UserUsageRecord:
    user_id: str
    tokens_prompt: int = 0
    tokens_completion: int = 0
    messages_today: int = 0
    images_generated_this_month: int = 0
    videos_generated_this_month: int = 0
    audio_generated_this_month: int = 0
    parallel_active_tasks: int = 0
    last_reset_date: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d"))

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class EntitlementEngine:
    """Server-side source of truth for subscription plans, quotas, and model access verification."""

    def __init__(self) -> None:
        self._plans: Dict[SubscriptionTier, PlanDetails] = {}
        self._usage_db: Dict[str, UserUsageRecord] = {}
        self._init_default_plans()

    def _init_default_plans(self) -> None:
        """Initializes default commercial and research tiers."""

        self._plans[SubscriptionTier.FREE] = PlanDetails(
            tier=SubscriptionTier.FREE,
            name="AURIX FREE",
            plan_id="aurix_free",
            tagline="Experience AURIX and get started with AI.",
            monthly_price_usd=0.0,
            monthly_price_inr=0.0,
            annual_discount_pct=0,
            daily_message_quota=100,
            token_budget_monthly=500000,
            file_upload_limit_mb=10,
            image_generation_quota_monthly=10,
            video_generation_quota_monthly=0,
            audio_generation_quota_monthly=15,
            parallel_tasks_limit=1,
            agent_execution_limit=2,
            allowed_families=[ModelFamily.ORIGIN.value],
            allowed_generations=["aurix.origin.1.0"],
            feature_flags={
                "basic_chat": True,
                "basic_reasoning": True,
                "file_analysis": True,
                "document_export": True,
                "advanced_coding": False,
                "swarm_consensus": False,
                "simulation_3d": False,
                "bio_lingua": False,
                "api_access": False,
            },
            description="Experience AURIX and get started with AI.",
            features=[
                "Basic conversational AI",
                "Access to eligible entry-level models",
                "Limited daily or monthly usage",
                "Basic file uploads where supported",
                "Basic document assistance",
                "Limited reasoning tasks",
                "Basic chat history",
                "Standard response priority",
                "Access to available free tools",
                "Community or self-service help",
            ],
            api_access="Disabled",
            support_level="Community & Self-Service",
            storage_allowance="10 MB",
            cta_text="Get Started Free",
            cta_action="free_signup",
        )

        self._plans[SubscriptionTier.PLUS] = PlanDetails(
            tier=SubscriptionTier.PLUS,
            name="AURIX PLUS",
            plan_id="aurix_plus",
            tagline="More room for everyday AI productivity.",
            monthly_price_usd=20.0,
            monthly_price_inr=1699.0,
            annual_discount_pct=17,
            daily_message_quota=500,
            token_budget_monthly=3000000,
            file_upload_limit_mb=50,
            image_generation_quota_monthly=100,
            video_generation_quota_monthly=5,
            audio_generation_quota_monthly=120,
            parallel_tasks_limit=3,
            agent_execution_limit=10,
            allowed_families=[ModelFamily.ORIGIN.value, ModelFamily.NOVA.value],
            allowed_generations=["aurix.origin.1.0", "aurix.origin.2.0", "aurix.nova.1.0"],
            feature_flags={
                "basic_chat": True,
                "basic_reasoning": True,
                "file_analysis": True,
                "document_export": True,
                "fast_inference": True,
                "voice_conversation": True,
                "advanced_coding": False,
                "swarm_consensus": False,
                "simulation_3d": False,
                "bio_lingua": False,
                "api_access": False,
            },
            description="More room for everyday AI productivity.",
            features=[
                "Higher usage allowance than Free",
                "Expanded access to eligible models",
                "Longer conversations where supported",
                "More file and document workflows",
                "Improved limits for reasoning",
                "Access to additional productivity tools",
                "Expanded conversation history",
                "Better usage allowance for supported multimodal tasks",
            ],
            api_access="Disabled",
            support_level="Standard Email Support",
            storage_allowance="50 MB",
            cta_text="Choose Plus",
            cta_action="plan_checkout",
        )

        self._plans[SubscriptionTier.PRO] = PlanDetails(
            tier=SubscriptionTier.PRO,
            name="AURIX PRO",
            plan_id="aurix_pro",
            tagline="Advanced intelligence for demanding individual work.",
            monthly_price_usd=50.0,
            monthly_price_inr=4199.0,
            annual_discount_pct=20,
            daily_message_quota=2000,
            token_budget_monthly=15000000,
            file_upload_limit_mb=250,
            image_generation_quota_monthly=500,
            video_generation_quota_monthly=25,
            audio_generation_quota_monthly=500,
            parallel_tasks_limit=8,
            agent_execution_limit=50,
            allowed_families=[
                ModelFamily.ORIGIN.value,
                ModelFamily.NOVA.value,
                ModelFamily.QUANTA.value,
                ModelFamily.SPECTRA.value,
                ModelFamily.VECTOR.value,
                ModelFamily.GENESIS.value,
            ],
            allowed_generations=[
                "aurix.origin.1.0",
                "aurix.origin.2.0",
                "aurix.nova.1.0",
                "aurix.quanta.1.0",
                "aurix.spectra.1.0",
                "aurix.vector.1.0",
                "aurix.genesis.1.0",
            ],
            feature_flags={
                "basic_chat": True,
                "basic_reasoning": True,
                "file_analysis": True,
                "document_export": True,
                "fast_inference": True,
                "voice_conversation": True,
                "advanced_coding": True,
                "multi_file_editing": True,
                "ast_transforms": True,
                "formal_logic": True,
                "vision_grounding": True,
                "dynamic_agents": True,
                "simulation_3d": True,
                "swarm_consensus": False,
                "bio_lingua": False,
                "api_access": True,
            },
            description="Advanced intelligence for demanding individual work.",
            features=[
                "Higher usage limits than Plus",
                "Access to eligible advanced reasoning models",
                "Coding and software development assistance",
                "Advanced research workflows",
                "Expanded file analysis",
                "More complex task planning",
                "Increased access to eligible AI agents",
                "Expanded multimodal capabilities",
                "Priority processing where supported",
                "Additional project and productivity features",
            ],
            api_access="Included (60 RPM)",
            api_rate_limits="60 RPM",
            support_level="Priority Email Support",
            storage_allowance="250 MB",
            cta_text="Choose Pro",
            cta_action="plan_checkout",
        )

        self._plans[SubscriptionTier.ULTRA] = PlanDetails(
            tier=SubscriptionTier.ULTRA,
            name="AURIX ULTRA",
            plan_id="aurix_ultra",
            tagline="Multi-agent swarm consensus, scientific discovery & 1M token context",
            monthly_price_usd=120.0,
            monthly_price_inr=9999.0,
            annual_discount_pct=20,
            daily_message_quota=5000,
            token_budget_monthly=45000000,
            file_upload_limit_mb=1000,
            image_generation_quota_monthly=1500,
            video_generation_quota_monthly=100,
            audio_generation_quota_monthly=2000,
            parallel_tasks_limit=20,
            agent_execution_limit=200,
            allowed_families=[
                ModelFamily.ORIGIN.value,
                ModelFamily.NOVA.value,
                ModelFamily.QUANTA.value,
                ModelFamily.SPECTRA.value,
                ModelFamily.VECTOR.value,
                ModelFamily.GENESIS.value,
                ModelFamily.SYNAPSE.value,
                ModelFamily.ENTROPY.value,
                ModelFamily.EPOCH.value,
            ],
            allowed_generations=[
                "aurix.origin.1.0",
                "aurix.origin.2.0",
                "aurix.nova.1.0",
                "aurix.quanta.1.0",
                "aurix.spectra.1.0",
                "aurix.vector.1.0",
                "aurix.genesis.1.0",
                "aurix.synapse.1.0",
                "aurix.entropy.1.0",
                "aurix.epoch.1.0",
            ],
            feature_flags={
                "basic_chat": True,
                "basic_reasoning": True,
                "file_analysis": True,
                "document_export": True,
                "fast_inference": True,
                "voice_conversation": True,
                "advanced_coding": True,
                "multi_file_editing": True,
                "ast_transforms": True,
                "formal_logic": True,
                "vision_grounding": True,
                "dynamic_agents": True,
                "simulation_3d": True,
                "swarm_consensus": True,
                "scientific_synthesis": True,
                "million_token_context": True,
                "bio_lingua": True,
                "api_access": True,
            },
            description="Extended capacity for intensive AI workflows.",
            features=[
                "Higher configured quotas than Pro",
                "Access to eligible premium models (SYNAPSE, ENTROPY, EPOCH)",
                "Increased complex-task allowances",
                "Expanded autonomous-agent execution",
                "Larger project and artifact allowances",
                "Higher limits for supported media workflows",
                "Expanded research and analysis capabilities",
                "Increased concurrency where infrastructure supports it",
                "Priority queue access where configured",
                "Expanded API rate limits and token budgets",
            ],
            api_access="Included (180 RPM)",
            api_rate_limits="180 RPM (High Throughput)",
            support_level="Priority Technical Support",
            storage_allowance="1 GB",
            cta_text="Choose Ultra",
            cta_action="plan_checkout",
        )

        self._plans[SubscriptionTier.ULTRA_PRO] = PlanDetails(
            tier=SubscriptionTier.ULTRA_PRO,
            name="AURIX ULTRA PRO",
            plan_id="aurix_ultra_pro",
            tagline="Maximum individual capacity for advanced AI workflows.",
            monthly_price_usd=250.0,
            monthly_price_inr=20999.0,
            annual_discount_pct=25,
            daily_message_quota=15000,
            token_budget_monthly=150000000,
            file_upload_limit_mb=5000,
            image_generation_quota_monthly=5000,
            video_generation_quota_monthly=300,
            audio_generation_quota_monthly=10000,
            parallel_tasks_limit=50,
            agent_execution_limit=1000,
            allowed_families=[f.value for f in ModelFamily if f != ModelFamily.NEUROLEARN],
            allowed_generations=[
                "aurix.origin.1.0",
                "aurix.origin.2.0",
                "aurix.nova.1.0",
                "aurix.quanta.1.0",
                "aurix.spectra.1.0",
                "aurix.vector.1.0",
                "aurix.genesis.1.0",
                "aurix.synapse.1.0",
                "aurix.entropy.1.0",
                "aurix.epoch.1.0",
                "aurix.apex.1.0",
            ],
            feature_flags={
                "basic_chat": True,
                "basic_reasoning": True,
                "file_analysis": True,
                "document_export": True,
                "fast_inference": True,
                "voice_conversation": True,
                "advanced_coding": True,
                "multi_file_editing": True,
                "ast_transforms": True,
                "formal_logic": True,
                "vision_grounding": True,
                "dynamic_agents": True,
                "simulation_3d": True,
                "swarm_consensus": True,
                "scientific_synthesis": True,
                "million_token_context": True,
                "bio_lingua": True,
                "frontier_apex": True,
                "priority_scheduling": True,
                "api_access": True,
            },
            description="Maximum individual capacity for advanced AI workflows.",
            features=[
                "Higher configured quotas than Ultra",
                "Access to eligible flagship models (AURIX APEX)",
                "Expanded reasoning and full-stack coding workflows",
                "Higher agent execution allowances",
                "Expanded supported multimodal generation",
                "Higher configured concurrency",
                "Increased project and storage allowances",
                "Advanced automation capabilities",
                "Priority support where included",
                "Expanded API capabilities & Webhook delivery",
            ],
            api_access="Full Access (300 RPM)",
            api_rate_limits="300 RPM (Dedicated Queue)",
            support_level="24/7 Priority Dedicated Support",
            storage_allowance="5 GB",
            cta_text="Choose Ultra Pro",
            cta_action="plan_checkout",
        )

        self._plans[SubscriptionTier.ENTERPRISE] = PlanDetails(
            tier=SubscriptionTier.ENTERPRISE,
            name="AURIX ENTERPRISE",
            plan_id="aurix_enterprise",
            tagline="Dedicated tenancy, SLA guarantee, custom on-prem clusters & SAML SSO",
            monthly_price_usd=1200.0,
            monthly_price_inr=99999.0,
            annual_discount_pct=25,
            daily_message_quota=100000,
            token_budget_monthly=1000000000,
            file_upload_limit_mb=25000,
            image_generation_quota_monthly=25000,
            video_generation_quota_monthly=2000,
            audio_generation_quota_monthly=50000,
            parallel_tasks_limit=250,
            agent_execution_limit=10000,
            allowed_families=[f.value for f in ModelFamily],
            allowed_generations=["*"],
            feature_flags={k: True for k in [
                "basic_chat", "basic_reasoning", "file_analysis", "document_export",
                "fast_inference", "voice_conversation", "advanced_coding", "multi_file_editing",
                "ast_transforms", "formal_logic", "vision_grounding", "dynamic_agents",
                "simulation_3d", "swarm_consensus", "scientific_synthesis", "million_token_context",
                "bio_lingua", "frontier_apex", "priority_scheduling", "api_access",
                "saml_sso", "audit_retention", "custom_cluster", "rbac_workspaces"
            ]},
            description="Secure, governed AI infrastructure for organizations.",
            features=[
                "Organization and team management with multi-tenant isolation",
                "Centralized administration with role-based access control (RBAC)",
                "Configurable usage policies and quota enforcement",
                "Organization-level usage reporting and billing analytics",
                "Immutable cryptographic audit logging",
                "Enterprise API access with custom SLAs",
                "Higher configurable rate limits & dedicated throughput",
                "Supported SAML / Okta / Azure AD SSO integrations",
                "Configurable data retention & private on-prem options",
                "Dedicated technical account executive & SLA guarantees",
                "Custom procurement, invoice billing, and master services contract",
            ],
            api_access="Enterprise Custom",
            api_rate_limits="1,000+ RPM (Custom SLA)",
            support_level="Dedicated TAM & 99.99% Uptime SLA",
            storage_allowance="25 GB+ Configurable",
            cta_text="Contact Enterprise Sales",
            cta_action="enterprise_sales",
            is_custom_pricing=True,
            custom_price_label="Custom Contract",
        )

        self._plans[SubscriptionTier.DEVELOPER] = PlanDetails(
            tier=SubscriptionTier.DEVELOPER,
            name="AURIX DEVELOPER",
            plan_id="aurix_developer",
            tagline="Metered pay-as-you-go programmatic model inference with fine-grained API keys",
            monthly_price_usd=0.0,
            monthly_price_inr=0.0,
            annual_discount_pct=0,
            daily_message_quota=50000,
            token_budget_monthly=50000000,
            file_upload_limit_mb=500,
            image_generation_quota_monthly=1000,
            video_generation_quota_monthly=50,
            audio_generation_quota_monthly=1000,
            parallel_tasks_limit=30,
            agent_execution_limit=200,
            allowed_families=[
                ModelFamily.ORIGIN.value,
                ModelFamily.NOVA.value,
                ModelFamily.VECTOR.value,
                ModelFamily.QUANTA.value,
            ],
            allowed_generations=["aurix.origin.1.0", "aurix.nova.1.0", "aurix.vector.1.0", "aurix.quanta.1.0"],
            feature_flags={
                "api_access": True,
                "metered_billing": True,
                "webhook_support": True,
                "sdk_bindings": True,
            },
            description="Build and integrate AI applications using the AURIX API.",
            features=[
                "Authenticated API key management & instant creation",
                "OpenAI SDK compatible REST gateway (/v1)",
                "Direct access to ORIGIN, NOVA, VECTOR, and QUANTA",
                "Full Server-Sent Events (SSE) streaming support",
                "Granular permission scopes & key revocation",
                "Real-time usage metering & token telemetry",
                "Interactive developer console & live inference playground",
                "Comprehensive Python, TypeScript, and cURL documentation",
            ],
            is_custom_pricing=True,
            custom_price_label="Pay-As-You-Go",
            api_access="Full Access",
            api_rate_limits="60 RPM (Scalable with Verified Usage)",
            storage_allowance="500 MB",
            support_level="Developer Community & API Support",
            availability="Available",
            cta_text="Start Building",
            cta_action="developer_onboarding",
        )
        self._plans[SubscriptionTier.DEVELOPER_API] = self._plans[SubscriptionTier.DEVELOPER]

        self._plans[SubscriptionTier.EDUCATION] = PlanDetails(
            tier=SubscriptionTier.EDUCATION,
            name="AURIX EDUCATION",
            plan_id="aurix_education",
            tagline="AI tools for educational institutions and academic teams",
            monthly_price_usd=0.0,
            monthly_price_inr=0.0,
            annual_discount_pct=0,
            daily_message_quota=20000,
            token_budget_monthly=200000000,
            file_upload_limit_mb=10000,
            image_generation_quota_monthly=5000,
            video_generation_quota_monthly=200,
            audio_generation_quota_monthly=5000,
            parallel_tasks_limit=50,
            agent_execution_limit=500,
            allowed_families=[
                ModelFamily.ORIGIN.value,
                ModelFamily.NOVA.value,
                ModelFamily.QUANTA.value,
                ModelFamily.VECTOR.value,
            ],
            allowed_generations=["aurix.origin.1.0", "aurix.nova.1.0", "aurix.quanta.1.0", "aurix.vector.1.0"],
            feature_flags={
                "basic_chat": True,
                "basic_reasoning": True,
                "file_analysis": True,
                "document_export": True,
                "fast_inference": True,
                "classroom_workspaces": True,
                "institutional_admin": True,
                "academic_paper_analysis": True,
                "api_access": True,
            },
            description="AI tools for educational institutions and academic teams.",
            features=[
                "Institution-managed accounts & campus licensing",
                "Educational AI workflows & course curriculum support",
                "Study, research, and academic paper assistance",
                "Document and syllabus analysis tools",
                "Classroom and departmental project spaces",
                "Centralized administrative usage oversight",
                "Institution-level API access where approved",
                "Dedicated onboarding and academic engineering support",
            ],
            is_custom_pricing=True,
            custom_price_label="Institutional Pricing",
            eligibility_rules="Accredited university, college, school, or academic research department.",
            api_access="Included",
            api_rate_limits="120 RPM (Institutional Pool)",
            storage_allowance="10 GB per Department",
            support_level="Institutional Academic Support",
            availability="Application Required",
            cta_text="Explore Education",
            cta_action="education_enquiry",
        )

        self._plans[SubscriptionTier.STUDENT] = PlanDetails(
            tier=SubscriptionTier.STUDENT,
            name="AURIX STUDENT",
            plan_id="aurix_student",
            tagline="Affordable AI assistance for students and learners",
            monthly_price_usd=9.0,
            monthly_price_inr=749.0,
            annual_discount_pct=21,
            daily_message_quota=600,
            token_budget_monthly=4000000,
            file_upload_limit_mb=100,
            image_generation_quota_monthly=150,
            video_generation_quota_monthly=10,
            audio_generation_quota_monthly=200,
            parallel_tasks_limit=4,
            agent_execution_limit=15,
            allowed_families=[
                ModelFamily.ORIGIN.value,
                ModelFamily.NOVA.value,
                ModelFamily.QUANTA.value,
                ModelFamily.VECTOR.value,
            ],
            allowed_generations=["aurix.origin.1.0", "aurix.origin.2.0", "aurix.nova.1.0", "aurix.quanta.1.0"],
            feature_flags={
                "basic_chat": True,
                "basic_reasoning": True,
                "file_analysis": True,
                "document_export": True,
                "study_assistance": True,
                "code_debugging": True,
                "coursework_review": True,
                "api_access": False,
            },
            description="Affordable AI assistance for students and learners.",
            features=[
                "Subsidized pricing for learners and students",
                "Study and coursework reasoning assistance",
                "Programming, debugging, and syntax guidance",
                "Assignment review and essay structure analysis",
                "Exam preparation and interactive knowledge testing",
                "Student project workspaces",
                "Access to ORIGIN and NOVA foundation models",
                "Standard priority response queues",
            ],
            eligibility_rules="Requires valid .edu or accredited institution student email verification.",
            api_access="Limited Trial",
            api_rate_limits="30 RPM",
            storage_allowance="100 MB",
            support_level="Standard Student Support",
            availability="Available",
            cta_text="Get Student Access",
            cta_action="student_access",
        )

        self._plans[SubscriptionTier.RESEARCH_LAB] = PlanDetails(
            tier=SubscriptionTier.RESEARCH_LAB,
            name="AURIX Research / Lab",
            tagline="Approved academic researchers with access to NEUROLEARN & experimental models",
            monthly_price_usd=0.0,
            monthly_price_inr=0.0,
            annual_discount_pct=0,
            daily_message_quota=10000,
            token_budget_monthly=100000000,
            file_upload_limit_mb=2000,
            image_generation_quota_monthly=1000,
            video_generation_quota_monthly=100,
            audio_generation_quota_monthly=1000,
            parallel_tasks_limit=20,
            agent_execution_limit=100,
            allowed_families=[
                ModelFamily.ORIGIN.value,
                ModelFamily.QUANTA.value,
                ModelFamily.ENTROPY.value,
                ModelFamily.NEUROLEARN.value,
            ],
            allowed_generations=[
                "aurix.origin.1.0",
                "aurix.quanta.1.0",
                "aurix.entropy.1.0",
                "aurix.neurolearn.1.0",
            ],
            feature_flags={
                "neurolearn_adaptation": True,
                "few_shot_distillation": True,
                "scientific_synthesis": True,
                "formal_logic": True,
                "research_benchmarks": True,
            },
            description="Dedicated tier for approved universities and safety researchers evaluating adaptive architectures.",
        )

    def get_plan(self, tier: SubscriptionTier) -> PlanDetails:
        """Retrieves plan details for a specific tier."""
        return self._plans[tier]

    def list_plans(self) -> List[PlanDetails]:
        """Returns all configured plan details."""
        return list(self._plans.values())

    def check_access(
        self,
        user_tier: SubscriptionTier,
        model_id: str,
        required_capability: Optional[str] = None,
    ) -> Tuple[bool, str]:
        """Server-side entitlement check verifying if user tier allows model and capability.
        
        Returns:
            Tuple of (is_allowed: bool, explanation_or_error: str)
        """
        # Auto mode is always permissible; routing will select an entitled model
        if model_id.lower() == "auto":
            return True, "Auto mode selects an entitled model for your tier."

        # Model catalog lookup
        manifest = global_model_registry.get_model(model_id)
        if not manifest:
            # Fallback check: check if it's an external provider key
            if model_id in ["aurix-local-assistant", "gemini-1.5-flash", "gpt-4o", "claude-3-5-sonnet", "ollama-local"]:
                return True, "Legacy/external provider mapping permitted."
            return False, f"Model identifier '{model_id}' does not exist in registry."

        # Verify tier entitlement
        plan = self._plans.get(user_tier)
        if not plan:
            return False, f"Invalid or unrecognized subscription tier: {user_tier.value}"

        # Wildcard check for enterprise
        if "*" in plan.allowed_generations:
            tier_allowed = True
        else:
            tier_allowed = (
                user_tier in manifest.allowed_subscription_tiers
                or manifest.model_id in plan.allowed_generations
                or manifest.family.value in plan.allowed_families
            )

        if not tier_allowed:
            required_tiers = [t.value.upper() for t in manifest.allowed_subscription_tiers]
            return False, (
                f"Model '{manifest.display_name}' requires an upgrade. "
                f"Eligible tiers: {', '.join(required_tiers)}. Your current tier: {user_tier.value.upper()}."
            )

        # Check required capability if specified
        if required_capability:
            cap_vals = [c.value for c in manifest.capabilities]
            if required_capability not in cap_vals:
                return False, f"Model '{manifest.display_name}' does not provide capability '{required_capability}'."

        return True, "Access granted."

    def check_quota(
        self,
        user_id: str,
        user_tier: SubscriptionTier,
        quota_type: str = "daily_messages",
        amount: int = 1,
    ) -> Tuple[bool, str]:
        """Verifies if user has sufficient quota for operation."""
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        if user_id not in self._usage_db:
            self._usage_db[user_id] = UserUsageRecord(user_id=user_id, last_reset_date=today)
        
        record = self._usage_db[user_id]
        if record.last_reset_date != today:
            record.messages_today = 0
            record.last_reset_date = today

        plan = self._plans[user_tier]

        if quota_type == "daily_messages":
            if record.messages_today + amount > plan.daily_message_quota:
                return False, f"Daily message quota exceeded ({record.messages_today}/{plan.daily_message_quota}). Resets tomorrow."
        elif quota_type == "images":
            if record.images_generated_this_month + amount > plan.image_generation_quota_monthly:
                return False, f"Monthly image generation quota exceeded ({record.images_generated_this_month}/{plan.image_generation_quota_monthly})."
        elif quota_type == "videos":
            if record.videos_generated_this_month + amount > plan.video_generation_quota_monthly:
                return False, f"Monthly video generation quota exceeded ({record.videos_generated_this_month}/{plan.video_generation_quota_monthly})."
        elif quota_type == "audio":
            if record.audio_generated_this_month + amount > plan.audio_generation_quota_monthly:
                return False, f"Monthly audio generation quota exceeded ({record.audio_generated_this_month}/{plan.audio_generation_quota_monthly})."
        elif quota_type == "parallel_tasks":
            if record.parallel_active_tasks + amount > plan.parallel_tasks_limit:
                return False, f"Parallel task limit reached ({record.parallel_active_tasks}/{plan.parallel_tasks_limit}). Wait for ongoing tasks."

        return True, "Quota verified."

    def record_usage(
        self,
        user_id: str,
        model_id: str,
        tokens_prompt: int,
        tokens_completion: int,
        capability: str = "chat",
    ) -> None:
        """Records telemetry for billing and rate-limiting."""
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        if user_id not in self._usage_db:
            self._usage_db[user_id] = UserUsageRecord(user_id=user_id, last_reset_date=today)
        
        record = self._usage_db[user_id]
        record.tokens_prompt += tokens_prompt
        record.tokens_completion += tokens_completion
        record.messages_today += 1

        if capability == "image_generation":
            record.images_generated_this_month += 1
        elif capability == "video_generation":
            record.videos_generated_this_month += 1
        elif capability in ["audio_generation", "voice_conversation"]:
            record.audio_generated_this_month += 1

    def get_user_usage(self, user_id: str) -> Dict[str, Any]:
        """Returns active usage statistics for the user."""
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        if user_id not in self._usage_db:
            return UserUsageRecord(user_id=user_id, last_reset_date=today).to_dict()
        return self._usage_db[user_id].to_dict()


# Global singleton instance
global_entitlement_engine = EntitlementEngine()
