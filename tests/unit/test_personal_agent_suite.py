"""Unit & Integration Test Suite for AURIX Personal AI Agent & Universal Services Suite.

Verifies Sections 7-11, 19, 24, 25:
- WhatsApp automation, templates, and delivery status
- Timezone-aware alarms, recurring reminders, and timers
- YouTube video scripts, SEO titles, descriptions, and thumbnail prompts
- Multi-platform social media campaigns, content calendars, and sentiment analysis
- IRCTC Tatkal train booking, doctor appointments, and explicit payment approval
- Contract analysis, government services, public safety alerts, and neutral fact-checking
- Universal Tool Gateway adapter and FastAPI REST endpoints
"""

import time
import pytest
import httpx

from aurix.server import app
from aurix.personal import (
    WhatsAppAutomationService,
    WhatsAppMessage,
    MessageDeliveryStatus,
    AlarmReminderSchedulerService,
    ReminderFrequency,
    ReminderStatus,
    YouTubeAutomationService,
    SocialMediaManagementService,
    SocialPlatform,
    BookingsAndPurchasesService,
    BookingCategory,
    BookingStatus,
    CivicAndLegalService,
)
from aurix.tools.personal_agent_tool import AurixPersonalAgentTool


def test_whatsapp_automation_lifecycle():
    service = WhatsAppAutomationService()

    # 1. Draft message with template variables
    msg = service.draft_message(
        recipient_phone="+919876543210",
        content="",
        template_name="appointment_reminder",
        template_variables={"name": "Aarav", "date": "tomorrow", "time": "11:00 AM"},
    )
    assert msg.message_id.startswith("wa_")
    assert msg.status == MessageDeliveryStatus.WAITING_FOR_APPROVAL
    assert "Aarav" in msg.content
    assert "11:00 AM" in msg.content
    assert msg.requires_approval is True

    # 2. Approve and send
    result = service.approve_and_send(msg.message_id, approver_user_id="lead_architect")
    assert result["success"] is True
    assert result["status"] == MessageDeliveryStatus.DELIVERED.value
    assert result["approved_by"] == "lead_architect"

    # 3. Summarize conversation thread
    thread = [
        {"sender": "client", "text": "Can we reschedule our sync to 3 PM?"},
        {"sender": "client", "text": "Also, please send the invoice."},
    ]
    summary = service.summarize_conversation(thread)
    assert summary["total_turns"] == 2
    assert len(summary["suggested_replies"]) >= 2


def test_scheduler_alarms_and_recurring_reminders():
    scheduler = AlarmReminderSchedulerService()

    # 1. Schedule one-time reminder
    now = time.time()
    item = scheduler.schedule_reminder(
        title="Review Q3 Financial Deliverable",
        due_timestamp=now + 3600.0,
        frequency=ReminderFrequency.ONCE,
        timezone_name="Asia/Kolkata",
        notes="High priority",
    )
    assert item.item_id.startswith("rem_")
    assert item.status == ReminderStatus.SCHEDULED

    # 2. Set countdown timer
    timer = scheduler.set_timer("Tea Timer", 120.0)
    assert timer.item_type == "timer"
    assert timer.target_timestamp > now

    # 3. List reminders
    items = scheduler.list_items()
    assert len(items) >= 2

    # 4. Cancel reminder
    cancelled = scheduler.cancel_item(item.item_id)
    assert cancelled is True
    assert scheduler.list_items(status=ReminderStatus.CANCELLED)[0]["item_id"] == item.item_id


def test_youtube_automation_package():
    service = YouTubeAutomationService()

    # 1. Search videos
    results = service.search_videos("Quantum Neural Networks", max_results=2)
    assert len(results) == 2
    assert "url" in results[0]

    # 2. Create production package
    pkg = service.create_video_package("Autonomous Multi-Agent Robotics")
    assert pkg.project_id.startswith("yt_proj_")
    assert len(pkg.generated_titles) >= 4
    assert len(pkg.script_scenes) == 4
    assert len(pkg.tags) >= 5
    assert "Autonomous" in pkg.description
    assert len(pkg.thumbnail_concept) > 0
    assert len(pkg.thumbnail_prompt) > 0

    # 3. Approve upload
    sched = service.approve_and_schedule_upload(pkg.project_id, scheduled_epoch_seconds=time.time() + 86400.0)
    assert sched["success"] is True
    assert sched["status"] == "SCHEDULED"


def test_social_media_campaigns_and_sentiment():
    service = SocialMediaManagementService()

    # 1. Generate LinkedIn post
    li_post = service.generate_campaign_post(SocialPlatform.LINKEDIN, "Zero-Trust Agent Security")
    assert li_post.platform == SocialPlatform.LINKEDIN
    assert "Zero-Trust" in li_post.caption
    assert len(li_post.hashtags) >= 4

    # 2. Generate 7-day calendar
    calendar = service.create_content_calendar("AI Ethics", days=7)
    assert len(calendar) == 7
    assert calendar[0]["day_number"] == 1

    # 3. Comment sentiment analysis
    comments = [
        "This is an amazing breakdown, super helpful!",
        "Great work, really appreciate the clear explanation.",
        "Could you explain the verification gate more?",
    ]
    sentiment = service.analyze_comments(comments)
    assert sentiment["dominant_sentiment"] == "POSITIVE"
    assert sentiment["sentiment_score"] > 0.6
    assert len(sentiment["recommended_replies"]) >= 2

    # 4. Approve and publish
    pub = service.approve_and_publish(li_post.post_id)
    assert pub["success"] is True
    assert pub["status"] == "PUBLISHED"


def test_bookings_tatkal_and_payment_approval():
    bookings = BookingsAndPurchasesService()

    # 1. Prepare IRCTC Tatkal train booking
    order = bookings.prepare_train_tatkal_booking(
        train_number="12952",
        from_station="NDLS",
        to_station="BCT",
        journey_date="2026-11-15",
        travel_class="3A",
        passengers=[
            {"name": "Priya Sharma", "age": 28, "gender": "F", "berth_preference": "Lower"},
            {"name": "Rahul Sharma", "age": 31, "gender": "M", "berth_preference": "Middle"},
        ],
    )
    assert order.order_id.startswith("irctc_tatkal_")
    assert order.category == BookingCategory.TRAIN_TATKAL
    # Crucial safety invariant: Must stop at CAPTCHA and review
    assert order.status == BookingStatus.STOPPED_AT_CAPTCHA
    assert order.captcha_required is True
    assert order.total_amount == 3700.0  # 1850 * 2

    # 2. Prepare doctor appointment
    doc = bookings.prepare_doctor_appointment(
        doctor_name="Dr. V. K. Sen",
        specialty="Cardiology",
        preferred_date="2026-11-16",
        preferred_time_slot="10:30 AM",
        patient_name="Priya Sharma",
        symptoms_summary="Routine annual preventive cardiac evaluation.",
    )
    assert doc.status == BookingStatus.REVIEW_REQUIRED
    assert doc.total_amount == 800.0

    # 3. Authorize payment and complete booking
    confirmed = bookings.solve_captcha_and_authorize_payment(
        order_id=order.order_id,
        human_solved_captcha="XYZ789",
        payment_authorized=True,
    )
    assert confirmed["success"] is True
    assert confirmed["status"] == "CONFIRMED"
    assert "TXN_" in confirmed["transaction_reference"]


def test_civic_legal_and_emergency_services():
    civic = CivicAndLegalService()

    # 1. Contract summarization
    contract_text = (
        "This Professional Services Agreement is entered into by Client and Consultant. "
        "Consultant shall indemnify Client against all third-party intellectual property claims. "
        "This agreement shall automatically renew for successive 1-year terms unless notice is provided 30 days prior."
    )
    rep = civic.summarize_contract(contract_text, title="Enterprise AI Agreement")
    assert rep.document_title == "Enterprise AI Agreement"
    assert len(rep.potential_risk_flags) >= 2
    assert "DISCLAIMER" in rep.legal_disclaimer

    # 2. Government services lookup
    services = civic.search_government_services("Passport Renewal")
    assert len(services) >= 1
    assert "Aadhaar" in services[0]["required_documents"][0]

    # 3. Public emergency alerts
    alerts = civic.get_public_emergency_alerts("IN-DL")
    assert len(alerts) >= 1
    assert "issuing_authority" in alerts[0]

    # 4. Fact check
    fact = civic.verify_fact_claim("Global satellite GPS orbits operate at approximately 20,200 km altitude.")
    assert fact["verdict"] == "VERIFIED_CONSISTENT"
    assert len(fact["primary_sources"]) >= 2


def test_personal_agent_tool_gateway():
    tool = AurixPersonalAgentTool()
    assert tool.name == "personal_agent_core"

    # Action: whatsapp_draft
    wa = tool.execute("whatsapp_draft", recipient_phone="+919876543210", content="Project files ready for review.")
    assert wa["status"] == MessageDeliveryStatus.WAITING_FOR_APPROVAL.value

    # Action: schedule_reminder
    rem = tool.execute("schedule_reminder", title="Team Standup", due_timestamp=time.time() + 600.0)
    assert rem["status"] == ReminderStatus.SCHEDULED.value

    # Action: booking_prepare_tatkal
    tatkal = tool.execute("booking_prepare_tatkal", train_number="12002", from_station="NDLS", to_station="BPL")
    assert tatkal["captcha_required"] is True

    # Action: legal_summarize_contract
    leg = tool.execute("legal_summarize_contract", document_text="Standard terms with liability cap.")
    assert "LEGAL DISCLAIMER" in leg["legal_disclaimer"]


@pytest.mark.asyncio
async def test_personal_agent_rest_endpoints():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. WhatsApp Draft
        wa_resp = await client.post(
            "/api/personal/whatsapp/draft",
            json={"recipient_phone": "+919999999999", "content": "Security audit complete."},
        )
        assert wa_resp.status_code == 200
        wa_data = wa_resp.json()
        assert wa_data["requires_approval"] is True
        msg_id = wa_data["message_id"]

        # 2. WhatsApp Approve
        appr_resp = await client.post(
            "/api/personal/whatsapp/approve",
            json={"message_id": msg_id, "approver_id": "security_admin"},
        )
        assert appr_resp.status_code == 200
        assert appr_resp.json()["status"] == MessageDeliveryStatus.DELIVERED.value

        # 3. Create & List Reminders
        rem_resp = await client.post(
            "/api/personal/reminders",
            json={"title": "Board Review", "due_timestamp": time.time() + 1000.0, "frequency": "DAILY"},
        )
        assert rem_resp.status_code == 200
        assert rem_resp.json()["frequency"] == "DAILY"

        list_resp = await client.get("/api/personal/reminders")
        assert list_resp.status_code == 200
        assert len(list_resp.json()["reminders"]) >= 1

        # 4. YouTube Package
        yt_resp = await client.post(
            "/api/personal/youtube/package",
            json={"topic": "Autonomous Planetary Meshes"},
        )
        assert yt_resp.status_code == 200
        assert len(yt_resp.json()["titles"]) >= 4

        # 5. Tatkal Booking & Payment Authorization
        tatkal_resp = await client.post(
            "/api/personal/bookings/tatkal",
            json={"train_number": "12951", "from_station": "BCT", "to_station": "NDLS", "journey_date": "2026-11-20"},
        )
        assert tatkal_resp.status_code == 200
        order_id = tatkal_resp.json()["order_id"]
        assert tatkal_resp.json()["captcha_required"] is True

        pay_resp = await client.post(
            "/api/personal/bookings/authorize_payment",
            json={"order_id": order_id, "captcha_solution": "K9M2", "payment_authorized": True},
        )
        assert pay_resp.status_code == 200
        assert pay_resp.json()["status"] == "CONFIRMED"

        # 6. Legal Summarize
        leg_resp = await client.post(
            "/api/personal/legal/summarize",
            json={"document_text": "Non-disclosure agreement with 2-year confidentiality term."},
        )
        assert leg_resp.status_code == 200
        assert len(leg_resp.json()["parties"]) == 2

        # 7. Civic Alerts
        alerts_resp = await client.get("/api/personal/civic/alerts?region_code=IN-DL")
        assert alerts_resp.status_code == 200
        assert len(alerts_resp.json()["alerts"]) >= 1
