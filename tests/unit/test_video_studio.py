"""Unit and API integration tests for AURIX Video Studio Suite."""

import os
import pytest
import httpx
from aurix.server import app
from aurix.video.timeline import VideoProject, TimelineClip, TrackType
from aurix.video.captions import CaptionEngine
from aurix.video.audio_processor import AudioDuckingEngine
from aurix.video.prompt_editor import PromptVideoEditor
from aurix.video.engine import VideoRenderEngine


def test_video_project_initialization():
    proj = VideoProject(title="Keynote Showcase", aspect_ratio="16:9")
    assert proj.title == "Keynote Showcase"
    assert proj.aspect_ratio == "16:9"
    assert len(proj.tracks) == 7
    track_ids = [t.track_id for t in proj.tracks]
    assert "track_v1" in track_ids
    assert "track_a1" in track_ids
    assert "track_c1" in track_ids


def test_timeline_clip_manipulation():
    proj = VideoProject(title="Clip Test")
    clip = TimelineClip(
        clip_id="c1",
        track_id="track_v1",
        track_type=TrackType.VIDEO.value,
        start_time=0.0,
        duration=10.0,
        name="Intro Footage",
    )
    added = proj.add_clip("track_v1", clip)
    assert added is True
    assert proj.get_total_duration() == 10.0

    # Split clip at 4.0s
    left, right = proj.split_clip("c1", 4.0)
    assert left is not None
    assert right is not None
    assert left.duration == 4.0
    assert right.duration == 6.0
    assert right.start_time == 4.0

    # Trim right clip
    trimmed = proj.trim_clip(right.clip_id, 4.0, 3.0)
    assert trimmed is True
    assert proj.get_total_duration() == 7.0

    # Remove right clip
    removed = proj.remove_clip(right.clip_id)
    assert removed is True
    assert proj.get_total_duration() == 4.0


def test_caption_engine_srt_and_vtt():
    engine = CaptionEngine()
    transcript = "AURIX AI provides verified autonomous agent intelligence."
    segments = engine.generate_captions_from_transcript(transcript, total_duration=6.0, words_per_segment=3)
    assert len(segments) >= 2
    assert segments[0].start_time == 0.0

    srt = engine.export_srt(segments)
    assert "-->" in srt
    assert "AURIX" in srt

    vtt = engine.export_vtt(segments)
    assert vtt.startswith("WEBVTT")


def test_audio_ducking_engine():
    engine = AudioDuckingEngine(ducking_db=-14.0)
    # Speech between 2.0s and 6.0s
    speech_intervals = [(2.0, 6.0)]
    keyframes = engine.generate_music_ducking_envelope(speech_intervals, total_duration=10.0, normal_volume=0.8)
    assert len(keyframes) >= 4
    # During speech, volume should be attenuated
    speech_keyframe = next(k for k in keyframes if 2.0 <= k.time_offset <= 6.0)
    assert speech_keyframe.volume_multiplier < 0.3


def test_prompt_video_editor():
    proj = VideoProject(title="Prompt Edit Test", aspect_ratio="16:9")
    clip = TimelineClip(
        clip_id="v1",
        track_id="track_v1",
        track_type=TrackType.VIDEO.value,
        start_time=0.0,
        duration=45.0,
        name="Source Footage",
    )
    proj.add_clip("track_v1", clip)

    # Prompt: "Cut the video to 30 seconds and convert to vertical 9:16 for YouTube Shorts"
    res = PromptVideoEditor.apply_prompt_edit(proj, "Cut the video to 30 seconds and make it 9:16 vertical shorts")
    assert res["success"] is True
    assert proj.aspect_ratio == "9:16"
    assert proj.get_total_duration() <= 30.0


def test_video_render_pipeline():
    engine = VideoRenderEngine()
    proj = VideoProject(title="Render Validation", aspect_ratio="16:9")
    clip = TimelineClip(
        clip_id="rv1",
        track_id="track_v1",
        track_type=TrackType.VIDEO.value,
        start_time=0.0,
        duration=4.0,
        name="Scene 1",
    )
    proj.add_clip("track_v1", clip)
    engine.save_project(proj)

    result = engine.render_project(proj.project_id, export_format="mp4")
    assert result["success"] is True
    assert os.path.exists(result["file_path"])
    assert result["file_size_bytes"] > 0
    assert result["sha256"] != ""
    assert "download_url" in result


@pytest.mark.asyncio
async def test_video_studio_api_endpoints():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. System status
        resp = await client.get("/api/video/system/status")
        assert resp.status_code == 200
        data = resp.json()
        assert "supported_codecs" in data

        # 2. Create project
        create_resp = await client.post("/api/video/projects", json={
            "title": "API Project",
            "aspect_ratio": "16:9",
            "resolution": "1920x1080",
            "fps": 30,
        })
        assert create_resp.status_code == 200
        proj_id = create_resp.json()["project"]["project_id"]

        # 3. Add clip
        clip_resp = await client.post(f"/api/video/projects/{proj_id}/clips", json={
            "track_id": "track_v1",
            "name": "API Clip",
            "start_time": 0.0,
            "duration": 5.0,
        })
        assert clip_resp.status_code == 200
        assert clip_resp.json()["success"] is True

        # 4. Prompt edit
        pe_resp = await client.post(f"/api/video/projects/{proj_id}/prompt-edit", json={
            "prompt": "Cut to 3 seconds and add captions",
        })
        assert pe_resp.status_code == 200
        assert pe_resp.json()["success"] is True

        # 5. Render
        render_resp = await client.post(f"/api/video/projects/{proj_id}/render", json={
            "export_format": "mp4",
        })
        assert render_resp.status_code == 200
        r_data = render_resp.json()
        assert r_data["success"] is True
        assert r_data["file_size_bytes"] > 0
