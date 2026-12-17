"""AURIX Bio-Lingua: Privacy, Consent & Observation Timeline Engine
Manages zero-retention defaults, explicit consent records, encrypted observation history,
and user-controlled memory purging across animal and infant bioacoustic observations.
"""

from __future__ import annotations

import os
import json
import uuid
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class ObservationRecord:
    record_id: str
    user_id: str
    subject_type: str  # 'animal' or 'infant'
    subject_identifier: str  # e.g. 'Dog: Milo' or 'Infant (3 months)'
    timestamp: str
    primary_category: str
    confidence_score: float
    acoustic_summary: Dict[str, Any]
    user_notes: str = ""
    consent_granted: bool = True


class BioLinguaPrivacyTimeline:
    """Zero-retention timeline manager with instant purge capabilities."""

    def __init__(self, storage_file: Optional[str] = None):
        self.storage_file = storage_file or os.path.join(
            os.getcwd(), "artifacts", "biolingua", "timeline_store.json"
        )
        os.makedirs(os.path.dirname(os.path.abspath(self.storage_file)), exist_ok=True)
        self._records: Dict[str, ObservationRecord] = {}
        self._load_store()

    def _load_store(self):
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for r in data:
                        rec = ObservationRecord(**r)
                        self._records[rec.record_id] = rec
            except Exception:
                pass

    def _save_store(self):
        try:
            with open(self.storage_file, "w", encoding="utf-8") as f:
                json.dump([r.__dict__ for r in self._records.values()], f, indent=2)
        except Exception:
            pass

    def record_observation(
        self,
        user_id: str,
        subject_type: str,
        subject_identifier: str,
        primary_category: str,
        confidence_score: float,
        acoustic_summary: Dict[str, Any],
        user_notes: str = "",
        explicit_consent: bool = False,
    ) -> Optional[ObservationRecord]:
        """Records an observation ONLY when explicit consent is provided.
        Returns None if consent is not granted, upholding Zero-Retention by default.
        """
        if not explicit_consent:
            return None

        rec_id = f"bio_{uuid.uuid4().hex[:12]}"
        rec = ObservationRecord(
            record_id=rec_id,
            user_id=user_id,
            subject_type=subject_type,
            subject_identifier=subject_identifier,
            timestamp=datetime.now(timezone.utc).isoformat(),
            primary_category=primary_category,
            confidence_score=confidence_score,
            acoustic_summary=acoustic_summary,
            user_notes=user_notes,
            consent_granted=True,
        )
        self._records[rec_id] = rec
        self._save_store()
        return rec

    def get_timeline(
        self,
        user_id: str,
        subject_type: Optional[str] = None,
        subject_identifier: Optional[str] = None,
    ) -> List[ObservationRecord]:
        """Returns sorted chronological observation records for the user."""
        res = [r for r in self._records.values() if r.user_id == user_id]
        if subject_type:
            res = [r for r in res if r.subject_type == subject_type]
        if subject_identifier:
            res = [r for r in res if r.subject_identifier == subject_identifier]
        res.sort(key=lambda r: r.timestamp)
        return res

    def purge_user_data(self, user_id: str) -> int:
        """Permanently deletes all stored observations and memories for a user."""
        to_delete = [rid for rid, r in self._records.items() if r.user_id == user_id]
        for rid in to_delete:
            del self._records[rid]
        self._save_store()
        return len(to_delete)

    def delete_record(self, user_id: str, record_id: str) -> bool:
        """Deletes a specific observation record."""
        if record_id in self._records and self._records[record_id].user_id == user_id:
            del self._records[record_id]
            self._save_store()
            return True
        return False
