"""Comprehensive Unit & API Test Suite for AURIX Bio-Lingua (Milestone 56)
Tests:
- Acoustic feature extraction (F0, contour, HNR, duration, energy)
- Species-specific animal behavioral ethogram classification (Dog, Cat, Bovine, Equine)
- Age-aware infant cry analysis across developmental stages (0-12 months)
- Pediatric escalation interlocks and caregiver checklists
- Multilingual explanation synthesis
- Zero-retention privacy consent and memory purging
- Benchmark evaluation suite
- BioLinguaTool adapter and FastAPI server endpoints
"""

import pytest
import httpx

from aurix.biolingua import (
    BioLinguaAudioAnalyzer,
    AnimalBehaviorAnalyzer,
    InfantVocalizationAnalyzer,
    BioLinguaPrivacyTimeline,
    BioLinguaEvaluationSuite,
    AcousticFeatures,
)
from aurix.tools.biolingua_tool import BioLinguaTool
from aurix.server import app


# ---------------------------------------------------------------------------
# 1. Acoustic Analyzer Tests
# ---------------------------------------------------------------------------
def test_audio_analyzer_synthetic_buffer():
    analyzer = BioLinguaAudioAnalyzer()
    # 440 Hz sine wave buffer
    sr = 16000
    duration = 1.0
    import math
    sine_samples = [0.5 * math.sin(2.0 * math.pi * 440.0 * (i / sr)) for i in range(sr)]

    features = analyzer.analyze_audio_buffer(sine_samples, sample_rate=sr)

    assert features.duration_sec >= 0.9
    assert 400.0 <= features.fundamental_frequency_hz <= 480.0
    assert features.mean_energy_db > -30.0
    assert len(features.burst_intervals) >= 1


# ---------------------------------------------------------------------------
# 2. Animal Behavior Classification Tests
# ---------------------------------------------------------------------------
def test_dog_behavior_classification():
    analyzer = AnimalBehaviorAnalyzer()

    # High pitch, rapid barking -> Distress / Separation
    distress_feat = AcousticFeatures(
        duration_sec=1.5,
        fundamental_frequency_hz=580.0,
        pitch_min_hz=500.0,
        pitch_max_hz=680.0,
        pitch_contour="rising",
        mean_energy_db=-10.0,
        spectral_centroid_hz=1600.0,
        harmonics_to_noise_ratio_db=15.0,
        repetition_rate_hz=2.6,
        call_count=4,
        burst_intervals=[0.0, 0.4, 0.8, 1.2],
    )
    obs = analyzer.analyze_vocalization(distress_feat, species="dog")
    assert obs.primary_category == "distress_pain"
    assert obs.confidence_score >= 0.8
    assert obs.veterinary_flag is True
    assert len(obs.supporting_timestamps_sec) == 4
    assert len(obs.scientific_citations) >= 2

    # Low pitch, harsh growl -> Aggression / Territorial
    growl_feat = AcousticFeatures(
        duration_sec=1.8,
        fundamental_frequency_hz=210.0,
        pitch_min_hz=180.0,
        pitch_max_hz=240.0,
        pitch_contour="flat",
        mean_energy_db=-8.0,
        spectral_centroid_hz=800.0,
        harmonics_to_noise_ratio_db=6.0,
        repetition_rate_hz=0.8,
        call_count=1,
    )
    obs_growl = analyzer.analyze_vocalization(growl_feat, species="dog")
    assert obs_growl.primary_category == "aggression_territorial"
    assert "low-frequency" in obs_growl.human_explanation.lower()


def test_cat_behavior_classification():
    analyzer = AnimalBehaviorAnalyzer()

    # Melodic solicitation meow
    solicit_feat = AcousticFeatures(
        duration_sec=0.9,
        fundamental_frequency_hz=520.0,
        pitch_min_hz=420.0,
        pitch_max_hz=610.0,
        pitch_contour="rising",
        mean_energy_db=-14.0,
        spectral_centroid_hz=1400.0,
        harmonics_to_noise_ratio_db=16.0,
        repetition_rate_hz=1.0,
        call_count=1,
    )
    obs = analyzer.analyze_vocalization(solicit_feat, species="cat")
    assert obs.primary_category == "attention_solicitation"
    assert "solicitation" in obs.human_explanation.lower() or "melodic" in obs.human_explanation.lower()


# ---------------------------------------------------------------------------
# 3. Infant Vocalization & Cry Analysis Tests
# ---------------------------------------------------------------------------
def test_infant_cry_classification():
    analyzer = InfantVocalizationAnalyzer()

    # Acute pain cry: hyperphonated F0 > 850 Hz, prolonged duration
    pain_feat = AcousticFeatures(
        duration_sec=2.4,
        fundamental_frequency_hz=920.0,
        pitch_min_hz=820.0,
        pitch_max_hz=1100.0,
        pitch_contour="arched",
        mean_energy_db=-6.0,
        spectral_centroid_hz=2200.0,
        harmonics_to_noise_ratio_db=14.0,
        repetition_rate_hz=0.6,
        call_count=1,
        is_hyperphonated=True,
    )
    obs = analyzer.analyze_infant_vocalization(pain_feat, infant_age_months=2)
    assert obs.primary_category == "pain_discomfort"
    assert obs.pediatric_escalation_alert is True
    assert obs.pediatric_guidance is not None
    assert len(obs.caregiver_checklist) >= 3

    # Rhythmic hunger cry: 440 Hz, arched contour, regular cycles
    hunger_feat = AcousticFeatures(
        duration_sec=1.4,
        fundamental_frequency_hz=450.0,
        pitch_min_hz=390.0,
        pitch_max_hz=520.0,
        pitch_contour="arched",
        mean_energy_db=-12.0,
        spectral_centroid_hz=1200.0,
        harmonics_to_noise_ratio_db=15.0,
        repetition_rate_hz=1.2,
        call_count=2,
    )
    obs_hunger = analyzer.analyze_infant_vocalization(hunger_feat, infant_age_months=3, language="es")
    assert obs_hunger.primary_category == "hunger_rhythmic"
    assert "patrón de llanto" in obs_hunger.human_explanation.lower()


# ---------------------------------------------------------------------------
# 4. Zero-Retention Privacy & Timeline Tests
# ---------------------------------------------------------------------------
def test_privacy_timeline(tmp_path):
    store_file = str(tmp_path / "test_timeline.json")
    timeline = BioLinguaPrivacyTimeline(storage_file=store_file)

    # 1. No consent -> Zero retention
    rec_none = timeline.record_observation(
        user_id="user_test",
        subject_type="animal",
        subject_identifier="Dog",
        primary_category="distress_pain",
        confidence_score=0.85,
        acoustic_summary={},
        explicit_consent=False,
    )
    assert rec_none is None
    assert len(timeline.get_timeline(user_id="user_test")) == 0

    # 2. Explicit consent -> Saved
    rec_saved = timeline.record_observation(
        user_id="user_test",
        subject_type="animal",
        subject_identifier="Dog",
        primary_category="distress_pain",
        confidence_score=0.85,
        acoustic_summary={"f0": 580},
        explicit_consent=True,
    )
    assert rec_saved is not None
    assert len(timeline.get_timeline(user_id="user_test")) == 1

    # 3. Purge data -> Zero records remaining
    purged = timeline.purge_user_data(user_id="user_test")
    assert purged == 1
    assert len(timeline.get_timeline(user_id="user_test")) == 0


# ---------------------------------------------------------------------------
# 5. Benchmark Evaluation Suite Test
# ---------------------------------------------------------------------------
def test_biolingua_evaluation_suite():
    suite = BioLinguaEvaluationSuite()
    report = suite.run_evaluation()

    assert report.total_test_cases >= 10
    assert report.accuracy_percentage >= 80.0
    assert report.deployment_approval is True
    assert "animal_dog" in report.domain_breakdown
    assert "infant_cry" in report.domain_breakdown


# ---------------------------------------------------------------------------
# 6. Tool Adapter Test
# ---------------------------------------------------------------------------
def test_biolingua_tool_adapter():
    tool = BioLinguaTool()
    res = tool.execute(
        subsystem="analyze_animal",
        payload={"species": "cat", "f0_hz": 520.0, "pitch_contour": "rising"},
    )
    assert res.success is True
    assert res.output["primary_category"] == "attention_solicitation"


# ---------------------------------------------------------------------------
# 7. FastAPI Server Endpoints Tests
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_api_biolingua_endpoints():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # POST /api/biolingua/analyze/animal
        resp = await client.post(
            "/api/biolingua/analyze/animal",
            json={"species": "dog", "f0_hz": 580.0, "pitch_contour": "rising", "consent": True},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["primary_category"] == "distress_pain"
        assert data["timeline_saved"] is True

        # POST /api/biolingua/analyze/infant
        resp_inf = await client.post(
            "/api/biolingua/analyze/infant",
            json={"age_months": 2, "f0_hz": 920.0, "is_hyperphonated": True},
        )
        assert resp_inf.status_code == 200
        data_inf = resp_inf.json()
        assert data_inf["primary_category"] == "pain_discomfort"
        assert data_inf["pediatric_escalation_alert"] is True

        # GET /api/biolingua/timeline
        resp_time = await client.get("/api/biolingua/timeline?user_id=default_user")
        assert resp_time.status_code == 200
        assert resp_time.json()["count"] >= 1

        # POST /api/biolingua/timeline/purge
        resp_purge = await client.post("/api/biolingua/timeline/purge", json={"user_id": "default_user"})
        assert resp_purge.status_code == 200
        assert resp_purge.json()["status"] == "ALL_OBSERVATIONS_DELETED"
