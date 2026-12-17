"""Universal Tool Gateway adapter for AURIX Bio-Lingua (Milestone 56).
Exposes animal behavior analysis, infant vocalization research,
and privacy-controlled observation timelines to the Aurix Agent Runtime.
"""

from __future__ import annotations

import base64
from typing import Dict, Any, List, Optional
from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.biolingua.audio_analyzer import BioLinguaAudioAnalyzer, AcousticFeatures
from aurix.biolingua.animal_behavior import AnimalBehaviorAnalyzer
from aurix.biolingua.infant_vocalization import InfantVocalizationAnalyzer
from aurix.biolingua.privacy_timeline import BioLinguaPrivacyTimeline


class BioLinguaTool(BaseTool):
    """Tool adapter for animal & infant bioacoustic communication intelligence."""

    name = "biolingua_core"
    description = (
        "Bio-Lingua communication intelligence: analyzes animal vocalizations (dogs, cats, cattle, horses, birds) "
        "and infant crying/vocalizations across acoustic F0, pitch contour, intensity, and duration. "
        "Evaluates behavioral categories with uncertainty calibration and zero-retention privacy safeguards."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(
        self,
        audio_analyzer: Optional[BioLinguaAudioAnalyzer] = None,
        animal_analyzer: Optional[AnimalBehaviorAnalyzer] = None,
        infant_analyzer: Optional[InfantVocalizationAnalyzer] = None,
        privacy_timeline: Optional[BioLinguaPrivacyTimeline] = None,
    ):
        self.audio_analyzer = audio_analyzer or BioLinguaAudioAnalyzer()
        self.animal_analyzer = animal_analyzer or AnimalBehaviorAnalyzer(self.audio_analyzer)
        self.infant_analyzer = infant_analyzer or InfantVocalizationAnalyzer(self.audio_analyzer)
        self.privacy_timeline = privacy_timeline or BioLinguaPrivacyTimeline()

    def execute(self, **kwargs: Any) -> ToolResult:
        subsystem = kwargs.get("subsystem", "")
        payload = kwargs.get("payload", {})

        try:
            if subsystem == "analyze_animal":
                species = payload.get("species", "dog")
                context = payload.get("context", "")
                user_id = payload.get("user_id", "default_user")
                explicit_consent = payload.get("consent", False)

                # Acoustic feature extraction
                if "wav_base64" in payload:
                    wav_bytes = base64.b64decode(payload["wav_base64"])
                    samples, sr = self.audio_analyzer.parse_wav_samples(wav_bytes)
                    features = self.audio_analyzer.analyze_audio_buffer(samples, sr)
                else:
                    # Synthetic / direct feature mode
                    features = AcousticFeatures(
                        duration_sec=payload.get("duration_sec", 1.2),
                        fundamental_frequency_hz=payload.get("f0_hz", 480.0),
                        pitch_min_hz=payload.get("pitch_min_hz", 400.0),
                        pitch_max_hz=payload.get("pitch_max_hz", 600.0),
                        pitch_contour=payload.get("pitch_contour", "arched"),
                        mean_energy_db=payload.get("energy_db", -12.0),
                        spectral_centroid_hz=payload.get("spectral_centroid_hz", 1400.0),
                        harmonics_to_noise_ratio_db=payload.get("hnr_db", 14.0),
                        repetition_rate_hz=payload.get("repetition_rate_hz", 1.8),
                        call_count=payload.get("call_count", 3),
                        burst_intervals=[0.0, 0.4, 0.8],
                    )

                obs = self.animal_analyzer.analyze_vocalization(features, species=species, context_notes=context)

                # Timeline recording if consented
                record = None
                if explicit_consent:
                    record = self.privacy_timeline.record_observation(
                        user_id=user_id,
                        subject_type="animal",
                        subject_identifier=f"{species.capitalize()} ({payload.get('name', 'Unnamed')})",
                        primary_category=obs.primary_category,
                        confidence_score=obs.confidence_score,
                        acoustic_summary=obs.acoustic_summary,
                        user_notes=context,
                        explicit_consent=True,
                    )

                return ToolResult(
                    success=True,
                    output={
                        "species": obs.species,
                        "primary_category": obs.primary_category,
                        "confidence_score": obs.confidence_score,
                        "epistemic_uncertainty": obs.epistemic_uncertainty,
                        "human_explanation": obs.human_explanation,
                        "acoustic_summary": obs.acoustic_summary,
                        "supporting_timestamps": obs.supporting_timestamps_sec,
                        "alternative_interpretations": obs.alternative_interpretations,
                        "veterinary_flag": obs.veterinary_flag,
                        "veterinary_recommendation": obs.veterinary_recommendation,
                        "citations": obs.scientific_citations,
                        "disclaimer": obs.disclaimer,
                        "timeline_saved": (record is not None),
                    },
                )

            elif subsystem == "analyze_infant":
                age_months = payload.get("age_months", 2)
                context = payload.get("context", "")
                language = payload.get("language", "en")
                user_id = payload.get("user_id", "default_user")
                explicit_consent = payload.get("consent", False)

                if "wav_base64" in payload:
                    wav_bytes = base64.b64decode(payload["wav_base64"])
                    samples, sr = self.audio_analyzer.parse_wav_samples(wav_bytes)
                    features = self.audio_analyzer.analyze_audio_buffer(samples, sr)
                else:
                    features = AcousticFeatures(
                        duration_sec=payload.get("duration_sec", 1.5),
                        fundamental_frequency_hz=payload.get("f0_hz", 450.0),
                        pitch_min_hz=payload.get("pitch_min_hz", 380.0),
                        pitch_max_hz=payload.get("pitch_max_hz", 550.0),
                        pitch_contour=payload.get("pitch_contour", "arched"),
                        mean_energy_db=payload.get("energy_db", -14.0),
                        spectral_centroid_hz=payload.get("spectral_centroid_hz", 1100.0),
                        harmonics_to_noise_ratio_db=payload.get("hnr_db", 12.0),
                        repetition_rate_hz=payload.get("repetition_rate_hz", 1.1),
                        call_count=payload.get("call_count", 2),
                        is_hyperphonated=payload.get("is_hyperphonated", False),
                        burst_intervals=[0.0, 0.7],
                    )

                obs_infant = self.infant_analyzer.analyze_infant_vocalization(
                    features, infant_age_months=age_months, context_notes=context, language=language
                )

                record = None
                if explicit_consent:
                    record = self.privacy_timeline.record_observation(
                        user_id=user_id,
                        subject_type="infant",
                        subject_identifier=f"Infant ({age_months} months)",
                        primary_category=obs_infant.primary_category,
                        confidence_score=obs_infant.confidence_score,
                        acoustic_summary=obs_infant.acoustic_indicators,
                        user_notes=context,
                        explicit_consent=True,
                    )

                return ToolResult(
                    success=True,
                    output={
                        "developmental_stage": obs_infant.developmental_stage,
                        "primary_category": obs_infant.primary_category,
                        "confidence_score": obs_infant.confidence_score,
                        "epistemic_uncertainty": obs_infant.epistemic_uncertainty,
                        "human_explanation": obs_infant.human_explanation,
                        "caregiver_checklist": obs_infant.caregiver_checklist,
                        "pediatric_escalation_alert": obs_infant.pediatric_escalation_alert,
                        "pediatric_guidance": obs_infant.pediatric_guidance,
                        "references": obs_infant.scientific_references,
                        "medical_disclaimer": obs_infant.medical_disclaimer,
                        "privacy_notice": obs_infant.privacy_notice,
                        "timeline_saved": (record is not None),
                    },
                )

            elif subsystem == "get_timeline":
                user_id = payload.get("user_id", "default_user")
                records = self.privacy_timeline.get_timeline(
                    user_id=user_id,
                    subject_type=payload.get("subject_type"),
                    subject_identifier=payload.get("subject_identifier"),
                )
                return ToolResult(
                    success=True,
                    output={"records": [r.__dict__ for r in records], "count": len(records)},
                )

            elif subsystem == "purge_data":
                user_id = payload.get("user_id", "default_user")
                deleted = self.privacy_timeline.purge_user_data(user_id=user_id)
                return ToolResult(
                    success=True,
                    output={"purged_records_count": deleted, "status": "ALL_OBSERVATIONS_DELETED"},
                )

            return ToolResult(success=False, output=None, error=f"Unknown biolingua action: '{subsystem}'")

        except Exception as ex:
            return ToolResult(success=False, output=None, error=f"BioLingua execution failed: {str(ex)}")
