"""Universal Tool Gateway adapter for Unified Multimodal Generation.

Provides governed access to image synthesis, video compilation, speech TTS,
audio transcription STT, generative music, and screen vision coordinate reasoning.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.multimodal.image_engine import ImageStyle, ImageAspectRatio
from aurix.multimodal.video_engine import CameraMotion
from aurix.multimodal.audio_engine import VoiceProfile, MusicGenre
from aurix.multimodal.unified_engine import UnifiedMultimodalEngine


class UnifiedMultimodalTool(BaseTool):
    """Tool adapter for the Unified Multimodal Generation Engine."""

    name = "multimodal"
    description = (
        "Generates images, video clips, speech (TTS), audio transcription (STT), "
        "generative music, and performs screen vision coordinate reasoning."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(self, engine: Optional[UnifiedMultimodalEngine] = None):
        self.engine = engine or UnifiedMultimodalEngine()

    def execute(
        self,
        action: str,
        prompt: Optional[str] = None,
        style: Optional[str] = None,
        aspect_ratio: Optional[str] = None,
        seed: Optional[int] = None,
        duration_seconds: Optional[float] = None,
        camera_motion: Optional[str] = None,
        text: Optional[str] = None,
        voice: Optional[str] = None,
        speed: float = 1.0,
        audio_path: Optional[str] = None,
        language: Optional[str] = "en",
        genre: Optional[str] = None,
        tempo_bpm: int = 85,
        screen_image_path: Optional[str] = None,
        before_image_path: Optional[str] = None,
        after_image_path: Optional[str] = None,
        query: Optional[str] = None,
        title: Optional[str] = None,
        image_prompt: Optional[str] = None,
        video_prompt: Optional[str] = None,
        voiceover_script: Optional[str] = None,
        music_prompt: Optional[str] = None,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes multimodal generation operations."""
        act = action.upper()

        try:
            if act == "GENERATE_IMAGE":
                if not prompt:
                    return ToolResult(success=False, output=None, error="GENERATE_IMAGE requires 'prompt'.")
                istyle = ImageStyle[style.upper()] if style else ImageStyle.PHOTOREALISTIC
                iar = ImageAspectRatio(aspect_ratio) if aspect_ratio else ImageAspectRatio.RATIO_16_9
                img = self.engine.image_engine.generate(prompt=prompt, style=istyle, aspect_ratio=iar, seed=seed)
                return ToolResult(success=True, output=img.to_dict())

            elif act == "GENERATE_VIDEO":
                if not prompt:
                    return ToolResult(success=False, output=None, error="GENERATE_VIDEO requires 'prompt'.")
                cam = CameraMotion[camera_motion.upper()] if camera_motion else CameraMotion.ZOOM_IN
                dur = duration_seconds if duration_seconds is not None else 5.0
                vid = self.engine.video_engine.generate_clip(prompt=prompt, duration_seconds=dur, camera_motion=cam)
                return ToolResult(success=True, output=vid.to_dict())

            elif act == "SYNTHESIZE_SPEECH":
                if not text:
                    return ToolResult(success=False, output=None, error="SYNTHESIZE_SPEECH requires 'text'.")
                vprofile = VoiceProfile[voice.upper()] if voice else VoiceProfile.NATURAL_FEMALE
                audio = self.engine.audio_engine.synthesize_speech(text=text, voice=vprofile, speed=speed)
                return ToolResult(success=True, output=audio.to_dict())

            elif act == "TRANSCRIBE_AUDIO":
                if not audio_path:
                    return ToolResult(success=False, output=None, error="TRANSCRIBE_AUDIO requires 'audio_path'.")
                trans = self.engine.audio_engine.transcribe_audio(audio_path_or_url=audio_path, language=language)
                return ToolResult(success=True, output=trans.to_dict())

            elif act == "GENERATE_MUSIC":
                if not prompt:
                    return ToolResult(success=False, output=None, error="GENERATE_MUSIC requires 'prompt'.")
                mgenre = MusicGenre[genre.upper()] if genre else MusicGenre.LO_FI_BEATS
                dur = duration_seconds if duration_seconds is not None else 15.0
                music = self.engine.audio_engine.generate_music(prompt=prompt, genre=mgenre, duration_seconds=dur, tempo_bpm=tempo_bpm)
                return ToolResult(success=True, output=music.to_dict())

            elif act == "ANALYZE_SCREEN":
                if not screen_image_path:
                    return ToolResult(success=False, output=None, error="ANALYZE_SCREEN requires 'screen_image_path'.")
                elements = self.engine.vision_pipeline.detect_elements(screen_image_path)
                grounded_point = None
                if query:
                    grounded_point = self.engine.vision_pipeline.ground_coordinate(query, elements)

                return ToolResult(
                    success=True,
                    output={
                        "total_elements": len(elements),
                        "elements": [el.to_dict() for el in elements],
                        "grounded_target": list(grounded_point) if grounded_point else None,
                    },
                )

            elif act == "COMPARE_SCREENS":
                if not before_image_path or not after_image_path:
                    return ToolResult(success=False, output=None, error="COMPARE_SCREENS requires 'before_image_path' and 'after_image_path'.")
                diff = self.engine.vision_pipeline.compare_screens(before_image_path, after_image_path)
                return ToolResult(success=True, output=diff.to_dict())

            elif act == "GENERATE_CAMPAIGN":
                if not title or not image_prompt or not video_prompt or not voiceover_script or not music_prompt:
                    return ToolResult(
                        success=False, output=None,
                        error="GENERATE_CAMPAIGN requires 'title', 'image_prompt', 'video_prompt', 'voiceover_script', and 'music_prompt'.",
                    )
                bundle = self.engine.generate_campaign_bundle(
                    title=title,
                    image_prompt=image_prompt,
                    video_prompt=video_prompt,
                    voiceover_script=voiceover_script,
                    music_prompt=music_prompt,
                )
                return ToolResult(success=True, output=bundle.to_dict())

            else:
                return ToolResult(
                    success=False, output=None,
                    error=f"Unsupported multimodal action '{action}'.",
                )

        except Exception as exc:
            return ToolResult(success=False, output=None, error=f"Error executing '{action}': {str(exc)}")
