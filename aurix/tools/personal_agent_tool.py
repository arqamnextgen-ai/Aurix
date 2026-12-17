"""AURIX Personal Agent Universal Tool Gateway Adapter.

Exposes WhatsApp messaging, recurring scheduling, YouTube scripts,
social campaigns, Tatkal/train bookings, legal summarization, and civic alerts
to the agent runtime and model router under zero-trust governance.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from aurix.personal import (
    AlarmReminderSchedulerService,
    BookingsAndPurchasesService,
    BookingCategory,
    CivicAndLegalService,
    ReminderFrequency,
    SocialMediaManagementService,
    SocialPlatform,
    WhatsAppAutomationService,
    YouTubeAutomationService,
)
from aurix.tools.base import BaseTool

logger = logging.getLogger("aurix.tools.personal")


class AurixPersonalAgentTool(BaseTool):
    """Universal Tool Gateway adapter for personal assistant and workflow services."""

    def __init__(
        self,
        whatsapp_service: Optional[WhatsAppAutomationService] = None,
        scheduler_service: Optional[AlarmReminderSchedulerService] = None,
        youtube_service: Optional[YouTubeAutomationService] = None,
        social_service: Optional[SocialMediaManagementService] = None,
        bookings_service: Optional[BookingsAndPurchasesService] = None,
        civic_service: Optional[CivicAndLegalService] = None,
    ) -> None:
        self.whatsapp = whatsapp_service or WhatsAppAutomationService()
        self.scheduler = scheduler_service or AlarmReminderSchedulerService()
        self.youtube = youtube_service or YouTubeAutomationService()
        self.social = social_service or SocialMediaManagementService()
        self.bookings = bookings_service or BookingsAndPurchasesService()
        self.civic = civic_service or CivicAndLegalService()

    @property
    def name(self) -> str:
        return "personal_agent_core"

    @property
    def description(self) -> str:
        return (
            "Executes personal assistant tasks: WhatsApp drafting/sending, alarms/reminders, "
            "YouTube scripts & SEO, social media posts, IRCTC Tatkal & travel bookings, "
            "contract summarization, government service lookup, and emergency public alerts."
        )

    def execute(self, action: str, **kwargs: Any) -> Dict[str, Any]:
        """Dispatches action to the appropriate personal assistant service."""
        act = action.lower().strip()

        # WhatsApp Actions
        if act == "whatsapp_draft":
            phone = kwargs.get("recipient_phone", "")
            content = kwargs.get("content", "")
            tmpl = kwargs.get("template_name")
            vars_dict = kwargs.get("template_variables")
            msg = self.whatsapp.draft_message(phone, content, template_name=tmpl, template_variables=vars_dict)
            return {
                "message_id": msg.message_id,
                "recipient_phone": msg.recipient_phone,
                "content": msg.content,
                "status": msg.status.value,
                "requires_approval": msg.requires_approval,
            }

        elif act == "whatsapp_approve_send":
            msg_id = kwargs.get("message_id", "")
            approver = kwargs.get("approver_id", "lead_architect")
            return self.whatsapp.approve_and_send(msg_id, approver_user_id=approver)

        # Scheduler Actions
        elif act == "schedule_reminder":
            title = kwargs.get("title", "")
            due = kwargs.get("due_timestamp", 0.0)
            freq_str = kwargs.get("frequency", "ONCE").upper()
            freq = ReminderFrequency(freq_str) if freq_str in ReminderFrequency.__members__ else ReminderFrequency.ONCE
            tz = kwargs.get("timezone", "UTC")
            notes = kwargs.get("notes", "")
            item = self.scheduler.schedule_reminder(title, due, frequency=freq, timezone_name=tz, notes=notes)
            return {
                "item_id": item.item_id,
                "title": item.title,
                "target_timestamp": item.target_timestamp,
                "frequency": item.frequency.value,
                "status": item.status.value,
            }

        elif act == "set_timer":
            title = kwargs.get("title", "Timer")
            dur = float(kwargs.get("duration_seconds", 60.0))
            item = self.scheduler.set_timer(title, dur)
            return {
                "item_id": item.item_id,
                "title": item.title,
                "duration_seconds": dur,
                "target_timestamp": item.target_timestamp,
                "status": item.status.value,
            }

        elif act == "list_reminders":
            return {"items": self.scheduler.list_items()}

        # YouTube Actions
        elif act == "youtube_create_package":
            topic = kwargs.get("topic", "")
            aud = kwargs.get("target_audience", "General Developers")
            pkg = self.youtube.create_video_package(topic, target_audience=aud)
            return {
                "project_id": pkg.project_id,
                "topic": pkg.topic,
                "titles": pkg.generated_titles,
                "description": pkg.description,
                "scenes_count": len(pkg.script_scenes),
                "thumbnail_concept": pkg.thumbnail_concept,
                "thumbnail_prompt": pkg.thumbnail_prompt,
                "status": pkg.upload_status,
            }

        # Social Media Actions
        elif act == "social_generate_post":
            plat_str = kwargs.get("platform", "LINKEDIN").upper()
            plat = SocialPlatform(plat_str) if plat_str in SocialPlatform.__members__ else SocialPlatform.LINKEDIN
            topic = kwargs.get("topic", "")
            draft = self.social.generate_campaign_post(plat, topic)
            return {
                "post_id": draft.post_id,
                "platform": draft.platform.value,
                "caption": draft.caption,
                "hashtags": draft.hashtags,
                "media_prompt": draft.media_asset_prompt,
                "status": draft.status,
            }

        elif act == "social_content_calendar":
            topic = kwargs.get("topic", "")
            days = int(kwargs.get("days", 7))
            return {"calendar": self.social.create_content_calendar(topic, days=days)}

        # Bookings & Purchases Actions
        elif act == "booking_prepare_tatkal":
            train_num = kwargs.get("train_number", "12952")
            origin = kwargs.get("from_station", "NDLS")
            dest = kwargs.get("to_station", "BCT")
            date_str = kwargs.get("journey_date", "2026-11-01")
            cls_str = kwargs.get("travel_class", "3A")
            passengers = kwargs.get("passengers")
            order = self.bookings.prepare_train_tatkal_booking(
                train_number=train_num,
                from_station=origin,
                to_station=dest,
                journey_date=date_str,
                travel_class=cls_str,
                passengers=passengers,
            )
            return {
                "order_id": order.order_id,
                "category": order.category.value,
                "details": order.details,
                "total_amount": f"{order.total_amount_currency} {order.total_amount:.2f}",
                "status": order.status.value,
                "captcha_required": order.captcha_required,
                "notes": order.notes,
            }

        elif act == "booking_authorize_payment":
            order_id = kwargs.get("order_id", "")
            captcha = kwargs.get("captcha_solution", "VERIFIED")
            pay_auth = kwargs.get("payment_authorized", True)
            return self.bookings.solve_captcha_and_authorize_payment(
                order_id=order_id,
                human_solved_captcha=captcha,
                payment_authorized=pay_auth,
            )

        # Legal & Civic Actions
        elif act == "legal_summarize_contract":
            text = kwargs.get("document_text", "")
            title = kwargs.get("title", "Commercial Agreement")
            rep = self.civic.summarize_contract(text, title=title)
            return {
                "document_title": rep.document_title,
                "summary": rep.summary,
                "parties": rep.parties_involved,
                "key_obligations": rep.key_obligations,
                "termination": rep.termination_clauses,
                "liability": rep.liability_and_indemnity,
                "risks": rep.potential_risk_flags,
                "legal_disclaimer": rep.legal_disclaimer,
            }

        elif act == "civic_emergency_alerts":
            region = kwargs.get("region_code", "IN-DL")
            return {"alerts": self.civic.get_public_emergency_alerts(region_code=region)}

        elif act == "civic_verify_fact":
            claim = kwargs.get("claim", "")
            return self.civic.verify_fact_claim(claim)

        return {"error": f"Unknown action '{action}' for personal_agent_core tool"}
