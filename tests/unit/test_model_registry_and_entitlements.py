"""Unit tests for AURIX Unified Model Registry, Subscription Entitlements, Auto Router, and Lifecycle Admin."""

import pytest
from fastapi.testclient import TestClient

from aurix.models.registry import (
    ModelFamily,
    ReleaseStatus,
    SubscriptionTier,
    ModelCapability,
    ModelManifest,
    ModelLimits,
    UnifiedModelRegistry,
    global_model_registry,
)
from aurix.subscriptions.entitlements import (
    EntitlementEngine,
    global_entitlement_engine,
)
from aurix.models.router import ModelRouter, global_model_router
from aurix.server import app


@pytest.fixture
def test_client():
    return TestClient(app)


class TestUnifiedModelRegistry:
    def test_all_eleven_families_registered(self):
        reg = UnifiedModelRegistry()
        models = reg.list_models()
        families = {m.family for m in models}
        expected = {
            ModelFamily.ORIGIN,
            ModelFamily.NOVA,
            ModelFamily.QUANTA,
            ModelFamily.SPECTRA,
            ModelFamily.VECTOR,
            ModelFamily.GENESIS,
            ModelFamily.SYNAPSE,
            ModelFamily.ENTROPY,
            ModelFamily.EPOCH,
            ModelFamily.APEX,
            ModelFamily.NEUROLEARN,
        }
        assert expected.issubset(families)

    def test_model_lookup(self):
        reg = UnifiedModelRegistry()
        origin = reg.get_model("aurix.origin.1.0")
        assert origin is not None
        assert origin.family == ModelFamily.ORIGIN
        assert origin.release_status == ReleaseStatus.STABLE
        assert origin.generation == "1.0"
        assert SubscriptionTier.FREE in origin.allowed_subscription_tiers

    def test_filtering(self):
        reg = UnifiedModelRegistry()
        free_models = reg.list_models(tier=SubscriptionTier.FREE)
        assert any(m.model_id == "aurix.origin.1.0" for m in free_models)
        assert not any(m.model_id == "aurix.apex.1.0" for m in free_models)

        vector_models = reg.list_models(family=ModelFamily.VECTOR)
        assert len(vector_models) >= 1
        assert vector_models[0].model_id == "aurix.vector.1.0"

    def test_lifecycle_status_update(self):
        reg = UnifiedModelRegistry()
        reg.update_release_status("aurix.origin.2.0", ReleaseStatus.STABLE, reason="Passed testing")
        updated = reg.get_model("aurix.origin.2.0")
        assert updated.release_status == ReleaseStatus.STABLE
        history = reg.get_lifecycle_history("aurix.origin.2.0")
        assert len(history) >= 2
        assert history[-1]["action"] == "STATUS_TRANSITION"

    def test_lifecycle_rollback(self):
        reg = UnifiedModelRegistry()
        target = reg.rollback("aurix.origin.2.0", rollback_reason="Critical latency regression")
        assert target is not None
        assert target.model_id == "aurix.origin.1.0"
        orig_2 = reg.get_model("aurix.origin.2.0")
        assert orig_2.release_status == ReleaseStatus.DEPRECATED


class TestEntitlementEngine:
    def test_eight_plans_configured(self):
        engine = EntitlementEngine()
        plans = engine.list_plans()
        assert len(plans) == 8
        tiers = {p.tier for p in plans}
        assert tiers == {
            SubscriptionTier.FREE,
            SubscriptionTier.PLUS,
            SubscriptionTier.PRO,
            SubscriptionTier.ULTRA,
            SubscriptionTier.ULTRA_PRO,
            SubscriptionTier.ENTERPRISE,
            SubscriptionTier.DEVELOPER_API,
            SubscriptionTier.RESEARCH_LAB,
        }

    def test_pricing_dual_currency(self):
        engine = EntitlementEngine()
        pro = engine.get_plan(SubscriptionTier.PRO)
        assert pro.monthly_price_usd == 50.0
        assert pro.monthly_price_inr == 4199.0

    def test_access_enforcement_prevents_privilege_escalation(self):
        engine = EntitlementEngine()
        # Free user cannot access APEX
        allowed, msg = engine.check_access(SubscriptionTier.FREE, "aurix.apex.1.0")
        assert not allowed
        assert "requires an upgrade" in msg

        # Free user cannot access VECTOR
        allowed_vec, _ = engine.check_access(SubscriptionTier.FREE, "aurix.vector.1.0")
        assert not allowed_vec

        # Free user CAN access ORIGIN 1.0
        allowed_origin, _ = engine.check_access(SubscriptionTier.FREE, "aurix.origin.1.0")
        assert allowed_origin

        # Pro user CAN access VECTOR 1.0
        allowed_pro, _ = engine.check_access(SubscriptionTier.PRO, "aurix.vector.1.0")
        assert allowed_pro

        # Enterprise user has wildcard access
        allowed_ent, _ = engine.check_access(SubscriptionTier.ENTERPRISE, "aurix.apex.1.0")
        assert allowed_ent

    def test_quota_tracking(self):
        engine = EntitlementEngine()
        user = "test_user_quota"
        # Initial check passes
        ok, _ = engine.check_quota(user, SubscriptionTier.FREE, "daily_messages", 1)
        assert ok

        # Exceed quota
        free_plan = engine.get_plan(SubscriptionTier.FREE)
        ok_exceed, err = engine.check_quota(user, SubscriptionTier.FREE, "daily_messages", free_plan.daily_message_quota + 5)
        assert not ok_exceed
        assert "quota exceeded" in err

        # Record usage
        engine.record_usage(user, "aurix.origin.1.0", 100, 250, "chat")
        usage = engine.get_user_usage(user)
        assert usage["tokens_prompt"] == 100
        assert usage["tokens_completion"] == 250
        assert usage["messages_today"] == 1


class TestModelRouter:
    def test_auto_route_by_tier_and_intent(self):
        router = ModelRouter()
        # Code question on Pro tier routes to VECTOR
        model_id, rationale = router.auto_route_model_id("write a python AST transformer function", user_tier=SubscriptionTier.PRO)
        assert model_id == "aurix.vector.1.0"
        assert "VECTOR" in rationale

        # Code question on Free tier routes to ORIGIN with disclosure
        model_id_free, rationale_free = router.auto_route_model_id("write a python function", user_tier=SubscriptionTier.FREE)
        assert model_id_free == "aurix.origin.1.0"
        assert "ORIGIN" in rationale_free

        # Math logic on Pro routes to QUANTA
        model_id_math, _ = router.auto_route_model_id("solve formal logic constraint proof equation", user_tier=SubscriptionTier.PRO)
        assert model_id_math == "aurix.quanta.1.0"

        # Swarm consensus on Ultra routes to SYNAPSE
        model_id_swarm, _ = router.auto_route_model_id("multi-agent swarm consensus coordination", user_tier=SubscriptionTier.ULTRA)
        assert model_id_swarm == "aurix.synapse.1.0"


from aurix.server import (
    get_model_registry,
    get_subscriptions,
    update_model_lifecycle,
    handle_chat,
    ChatRequest,
    AdminLifecycleRequest,
)


class TestServerEndpoints:
    def test_get_models_registry(self):
        data = get_model_registry()
        assert "families" in data
        assert "models" in data
        assert len(data["families"]) == 11
        assert len(data["models"]) >= 11

    def test_get_subscriptions(self):
        data = get_subscriptions()
        assert "plans" in data
        assert len(data["plans"]) == 8

    def test_admin_lifecycle_endpoints(self):
        # Promote preview model
        res = update_model_lifecycle(AdminLifecycleRequest(
            model_id="aurix.origin.2.0",
            action="promote",
            target_status="STABLE",
            reason="Test Promotion",
        ))
        assert res["model"]["release_status"] == "STABLE"

        # Rollback model
        res_rb = update_model_lifecycle(AdminLifecycleRequest(
            model_id="aurix.origin.2.0",
            action="rollback",
            reason="Test Rollback",
        ))
        assert res_rb["current_model"]["model_id"] == "aurix.origin.1.0"

    def test_chat_entitlement_fallback(self):
        # A free user requesting APEX should be gracefully downgraded to ORIGIN without response text pollution
        data = handle_chat(ChatRequest(
            prompt="Hello world",
            model_id="aurix.apex.1.0",
            user_tier="free",
        ))
        assert data["model_id"] == "aurix.origin.1.0"
        assert "Plan Notice:" not in data["response"]
        assert data.get("entitlement_status") is not None
        assert data["entitlement_status"]["downgraded"] is True

    def test_chat_auto_mode(self):
        data = handle_chat(ChatRequest(
            prompt="Explain the difference between classical and quantum computing",
            model_id="auto",
            user_tier="free",
        ))
        assert data["model_id"] == "aurix.origin.1.0"

        assert any("Auto Mode:" in step for step in data["reasoning_steps"])

