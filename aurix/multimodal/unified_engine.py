"""Unified Multimodal Engine orchestrating creation across all media types.

Combines image synthesis, video compilation, voiceover narration, background music,
and vision reasoning into synchronized media packages.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid

from aurix.multimodal.image_engine import ImageGenerationEngine, ImageStyle, ImageAspectRatio, GeneratedImage
from aurix.multimodal.video_engine import VideoSynthesisEngine, CameraMotion, StoryboardScene, GeneratedVideo
from aurix.multimodal.audio_engine import AudioSynthesisEngine, VoiceProfile, MusicGenre, GeneratedAudio, TranscriptionResult
from aurix.multimodal.screen_vision import ScreenVisionPipeline, ScreenVisionElement, ScreenVisualDifference
from aurix.multimodal.generator import MultimodalGenerator, MultimodalRequest, MultimodalArtifact, Modality


@dataclass
class MediaPackageBundle:
    """A synchronized multi-asset media package for marketing, releases, or documentation."""
    bundle_id: str
    campaign_title: str
    image_asset: GeneratedImage
    video_asset: GeneratedVideo
    voiceover_asset: GeneratedAudio
    background_music_asset: GeneratedAudio
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "bundle_id": self.bundle_id,
            "campaign_title": self.campaign_title,
            "image": self.image_asset.to_dict(),
            "video": self.video_asset.to_dict(),
            "voiceover": self.voiceover_asset.to_dict(),
            "music": self.background_music_asset.to_dict(),
            "created_at": self.created_at,
        }


class UnifiedMultimodalEngine:
    """Master orchestrator for all text, image, video, audio, and vision generation."""

    def __init__(
        self,
        image_engine: Optional[ImageGenerationEngine] = None,
        video_engine: Optional[VideoSynthesisEngine] = None,
        audio_engine: Optional[AudioSynthesisEngine] = None,
        vision_pipeline: Optional[ScreenVisionPipeline] = None,
        text_diagram_gen: Optional[MultimodalGenerator] = None,
    ):
        self.image_engine = image_engine or ImageGenerationEngine()
        self.video_engine = video_engine or VideoSynthesisEngine()
        self.audio_engine = audio_engine or AudioSynthesisEngine()
        self.vision_pipeline = vision_pipeline or ScreenVisionPipeline()
        self.text_diagram_gen = text_diagram_gen or MultimodalGenerator()

    def generate_campaign_bundle(
        self,
        title: str,
        image_prompt: str,
        video_prompt: str,
        voiceover_script: str,
        music_prompt: str,
        style: ImageStyle = ImageStyle.PHOTOREALISTIC,
    ) -> MediaPackageBundle:
        """Synthesizes a complete synchronized media campaign bundle."""
        # 1. Image
        img = self.image_engine.generate(prompt=image_prompt, style=style, aspect_ratio=ImageAspectRatio.RATIO_16_9)

        # 2. Video
        vid = self.video_engine.generate_clip(prompt=video_prompt, duration_seconds=6.0, camera_motion=CameraMotion.ZOOM_IN)

        # 3. Voiceover TTS
        voice = self.audio_engine.synthesize_speech(text=voiceover_script, voice=VoiceProfile.EXECUTIVE)

        # 4. Background Music
        music = self.audio_engine.generate_music(prompt=music_prompt, genre=MusicGenre.CINEMATIC_ORCHESTRAL, duration_seconds=15.0)

        return MediaPackageBundle(
            bundle_id=f"bundle-{uuid.uuid4().hex[:8]}",
            campaign_title=title,
            image_asset=img,
            video_asset=vid,
            voiceover_asset=voice,
            background_music_asset=music,
        )
