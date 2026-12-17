"""Unit tests for AURIX Subscription Pricing, Entitlement Engine, and Inquiries API."""

import pytest
import httpx
from aurix.server import app
from aurix.models.registry import SubscriptionTier
from aurix.subscriptions.entitlements import global_entitlement_engine


def test_nine_subscription_plans_exist_in_entitlements():
    """Verify that all nine required subscription plans are configured in the entitlements engine."""
    required_tiers = [
        SubscriptionTier.FREE,
        SubscriptionTier.PLUS,
        SubscriptionTier.PRO,
        SubscriptionTier.ULTRA,
        SubscriptionTier.ULTRA_PRO,
        SubscriptionTier.ENTERPRISE,
        SubscriptionTier.EDUCATION,
        SubscriptionTier.STUDENT,
        SubscriptionTier.DEVELOPER,
    ]
    for tier in required_tiers:
        ent = global_entitlement_engine.get_plan(tier)
        assert ent is not None, f"Entitlement for tier {tier} must exist"
        assert ent.name.startswith("AURIX")
        assert ent.plan_id.startswith("aurix_")
        assert len(ent.features) > 0


def test_plus_and_pro_plans_are_distinct():
    """Verify Plus and Pro plans are distinct in quotas and features."""
    plus_ent = global_entitlement_engine.get_plan(SubscriptionTier.PLUS)
    pro_ent = global_entitlement_engine.get_plan(SubscriptionTier.PRO)

    assert plus_ent.name == "AURIX PLUS"
    assert pro_ent.name == "AURIX PRO"
    assert plus_ent.monthly_price_usd < pro_ent.monthly_price_usd
    assert plus_ent.daily_message_quota < pro_ent.daily_message_quota
    assert plus_ent.token_budget_monthly < pro_ent.token_budget_monthly
    assert plus_ent.api_access == "Disabled"
    assert "Included" in pro_ent.api_access


@pytest.mark.asyncio
async def test_plans_api_endpoint():
    """Verify /v1/plans returns all nine plans with required configuration schema fields."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/v1/plans")
        assert response.status_code == 200
        data = response.json()
        assert "plans" in data
        assert "supported_currencies" in data
        assert "USD" in data["supported_currencies"]
        assert "INR" in data["supported_currencies"]

        plans = data["plans"]
        plan_names = [p["name"] for p in plans]

        expected_names = [
            "AURIX FREE",
            "AURIX PLUS",
            "AURIX PRO",
            "AURIX ULTRA",
            "AURIX ULTRA PRO",
            "AURIX ENTERPRISE",
            "AURIX EDUCATION",
            "AURIX STUDENT",
            "AURIX DEVELOPER",
        ]
        for expected in expected_names:
            assert expected in plan_names, f"Expected {expected} in /v1/plans"

        # Verify schema fields for a sample plan
        pro_plan = next(p for p in plans if p["name"] == "AURIX PRO")
        schema_fields = [
            "plan_id",
            "name",
            "description",
            "monthly_price_usd",
            "monthly_price_inr",
            "currency",
            "billing_period",
            "features",
            "included_usage",
            "usage_reset_period",
            "model_entitlements",
            "agent_entitlements",
            "api_access",
            "api_rate_limits",
            "storage_allowance",
            "support_level",
            "availability",
            "eligibility_rules",
        ]
        for field in schema_fields:
            assert field in pro_plan, f"Field '{field}' missing from plan schema"


@pytest.mark.asyncio
async def test_enterprise_inquiry_workflow():
    """Verify enterprise inquiry validation and submission."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # Test valid submission
        res = await client.post(
            "/v1/enterprise/inquiry",
            json={
                "company": "Acme Global Solutions",
                "name": "Jane Enterprise",
                "email": "jane@acmeglobal.com",
                "seats": "100-500",
                "requirements": "Dedicated VPC and custom SLA",
            },
        )
        assert res.status_code == 200
        body = res.json()
        assert body["status"] == "success"
        assert "inquiry_id" in body
        assert "Enterprise sales inquiry received" in body["message"]

        # Test missing required field
        res_invalid = await client.post(
            "/v1/enterprise/inquiry",
            json={"name": "Jane"},
        )
        assert res_invalid.status_code == 400


@pytest.mark.asyncio
async def test_education_inquiry_workflow():
    """Verify education institutional inquiry validation and submission."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        res = await client.post(
            "/v1/education/inquiry",
            json={
                "institution": "MIT Department of EECS",
                "department": "Artificial Intelligence",
                "name": "Prof. Gerald Sussman",
                "email": "sussman@csail.mit.edu",
                "role": "Professor",
                "student_count": "500+",
            },
        )
        assert res.status_code == 200
        body = res.json()
        assert body["status"] == "success"
        assert "inquiry_id" in body
        assert "inq-edu-" in body["inquiry_id"]


@pytest.mark.asyncio
async def test_student_verification_workflow():
    """Verify student verification endpoint checks email domain."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # .edu email is automatically marked eligible
        res_edu = await client.post(
            "/v1/student/verify",
            json={
                "email": "student@harvard.edu",
                "school": "Harvard University",
                "grad_year": "2026",
            },
        )
        assert res_edu.status_code == 200
        assert res_edu.json()["eligible"] is True

        # non-.edu email triggers manual review required
        res_other = await client.post(
            "/v1/student/verify",
            json={
                "email": "alex@gmail.com",
                "school": "City College",
                "grad_year": "2027",
            },
        )
        assert res_other.status_code == 200
        assert res_other.json()["eligible"] is False
        assert res_other.json()["status_code"] == "manual_review_required"
