"""Unit tests for Aurix Unified Multimodal Generation Engine (Milestone 15).

Validates ImageGenerationEngine, VideoSynthesisEngine, AudioSynthesisEngine,
ScreenVisionPipeline, UnifiedMultimodalEngine, and UnifiedMultimodalTool.
"""

import pytest
from aurix.multimodal.image_engine import (
    ImageGenerationEngine,
    ImageStyle,
    ImageAspectRatio,
    GeneratedImage,
)
from aurix.multimodal.video_engine import (
    VideoSynthesisEngine,
    CameraMotion,
    StoryboardScene,
    GeneratedVideo,
)
from aurix.multimodal.audio_engine import (
    AudioSynthesisEngine,
    VoiceProfile,
    MusicGenre,
    GeneratedAudio,
    TranscriptionResult,
)
from aurix.multimodal.screen_vision import (
    ScreenVisionPipeline,
    ScreenVisionElement,
    ScreenVisualDifference,
)
from aurix.multimodal.unified_engine import (
    UnifiedMultimodalEngine,
    MediaPackageBundle,
)
from aurix.tools.multimodal_tool import UnifiedMultimodalTool


class TestImageGenerationEngine:
    """Tests for image synthesis, prompt enhancement, and aspect ratio mapping."""

    def test_image_generation_and_enhancement(self):
        engine = ImageGenerationEngine()
        img = engine.generate(
            prompt="Futuristic neural network server room",
            style=ImageStyle.CYBERPUNK,
            aspect_ratio=ImageAspectRatio.RATIO_16_9,
            seed=42,
        )

        assert img.image_id.startswith("img-")
        assert img.width == 1344
        assert img.height == 768
        assert "neon glow" in img.enhanced_prompt.lower()
        assert img.seed == 42

        # Verify gallery storage
        retrieved = engine.get_image(img.image_id)
        assert retrieved is not None
        assert retrieved.prompt == img.prompt


class TestVideoSynthesisEngine:
    """Tests for video clip synthesis and multi-scene storyboard compilation."""

    def test_clip_and_storyboard_production(self):
        engine = VideoSynthesisEngine()

        clip = engine.generate_clip(
            prompt="Drone flyover of quantum datacenter",
            duration_seconds=5.0,
            camera_motion=CameraMotion.ZOOM_IN,
        )
        assert clip.total_duration_seconds == 5.0
        assert len(clip.scenes) == 1
        assert clip.scenes[0].camera_motion == CameraMotion.ZOOM_IN

        scenes = [
            StoryboardScene(scene_index=1, prompt="Opening exterior view", duration_seconds=3.0, camera_motion=CameraMotion.PAN_RIGHT),
            StoryboardScene(scene_index=2, prompt="Close-up of AI core", duration_seconds=4.0, camera_motion=CameraMotion.ZOOM_IN),
        ]
        production = engine.create_storyboard_production(title="Product Showcase", scenes=scenes)
        assert production.total_duration_seconds == 7.0
        assert len(production.scenes) == 2


class TestAudioSynthesisEngine:
    """Tests for TTS speech, STT transcription, and generative music."""

    def test_speech_tts_and_music(self):
        engine = AudioSynthesisEngine()

        speech = engine.synthesize_speech(
            text="Welcome to the next generation of autonomous enterprise software.",
            voice=VoiceProfile.EXECUTIVE,
        )
        assert speech.audio_type == "SPEECH_TTS"
        assert speech.duration_seconds > 0
        assert speech.metadata["voice"] == "EXECUTIVE"

        music = engine.generate_music(
            prompt="Uplifting tech background melody",
            genre=MusicGenre.AMBIENT_ELECTRONIC,
            duration_seconds=10.0,
        )
        assert music.audio_type == "MUSIC"
        assert music.duration_seconds == 10.0

    def test_speech_to_text_transcription(self):
        engine = AudioSynthesisEngine()
        trans = engine.transcribe_audio(audio_path_or_url="test_speech.wav")
        assert trans.confidence > 0.90
        assert len(trans.segments) >= 1
        assert "Aurix" in trans.text


class TestScreenVisionPipeline:
    """Tests for UI element detection, coordinate grounding, and visual differences."""

    def test_ui_detection_and_coordinate_grounding(self):
        pipeline = ScreenVisionPipeline()
        elements = pipeline.detect_elements("dashboard.png")
        assert len(elements) >= 3

        # Ground coordinate for submit button
        submit_point = pipeline.ground_coordinate("Submit", elements)
        assert submit_point == (525, 725)

        # Non-matching query
        assert pipeline.ground_coordinate("NonExistentComponent", elements) is None

    def test_screen_visual_difference(self):
        pipeline = ScreenVisionPipeline()

        # Same screen -> no change
        same_diff = pipeline.compare_screens("screen1.png", "screen1.png")
        assert same_diff.has_changed is False
        assert same_diff.change_percentage == 0.0

        # Different screens -> state change detected
        diff = pipeline.compare_screens("screen1.png", "screen2.png")
        assert diff.has_changed is True
        assert diff.change_percentage > 0.0
        assert len(diff.changed_bounding_boxes) > 0


class TestUnifiedMultimodalTool:
    """Tests for UnifiedMultimodalTool UniversalToolGateway execution."""

    def test_tool_workflow(self):
        tool = UnifiedMultimodalTool()

        # 1. Image
        img_res = tool.execute(action="GENERATE_IMAGE", prompt="Cyber city skyline", style="CYBERPUNK")
        assert img_res.success is True
        assert "image_url_or_path" in img_res.output

        # 2. Video
        vid_res = tool.execute(action="GENERATE_VIDEO", prompt="Orbital station approach", camera_motion="ORBIT")
        assert vid_res.success is True
        assert "video_url_or_path" in vid_res.output

        # 3. Speech TTS
        tts_res = tool.execute(action="SYNTHESIZE_SPEECH", text="Execution verified successfully.")
        assert tts_res.success is True
        assert tts_res.output["audio_type"] == "SPEECH_TTS"

        # 4. Screen grounding
        screen_res = tool.execute(action="ANALYZE_SCREEN", screen_image_path="test.png", query="Submit")
        assert screen_res.success is True
        assert screen_res.output["grounded_target"] == [525, 725]

        # 5. Campaign bundle
        camp_res = tool.execute(
            action="GENERATE_CAMPAIGN",
            title="Launch Event",
            image_prompt="Hero banner",
            video_prompt="Teaser clip",
            voiceover_script="Introducing Aurix 2.0",
            music_prompt="Hero synth track",
        )
        assert camp_res.success is True
        assert "image" in camp_res.output
        assert "video" in camp_res.output
        assert "voiceover" in camp_res.output

    def test_tool_dry_run(self):
        tool = UnifiedMultimodalTool()
        dry_res = tool.dry_run(action="GENERATE_IMAGE", prompt="Test")
        assert dry_res.success is True
        assert dry_res.dry_run is True
