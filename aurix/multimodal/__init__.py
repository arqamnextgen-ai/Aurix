"""Aurix Unified Multimodal Generation Engine Package.

Provides generation pipelines across text, architecture diagrams, images,
videos, audio speech (TTS), audio transcription (STT), generative music,
and screen vision coordinate reasoning.
"""

from aurix.multimodal.generator import (
    MultimodalGenerator,
    MultimodalRequest,
    MultimodalArtifact,
    Modality,
)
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

__all__ = [
    "MultimodalGenerator",
    "MultimodalRequest",
    "MultimodalArtifact",
    "Modality",
    "ImageGenerationEngine",
    "ImageStyle",
    "ImageAspectRatio",
    "GeneratedImage",
    "VideoSynthesisEngine",
    "CameraMotion",
    "StoryboardScene",
    "GeneratedVideo",
    "AudioSynthesisEngine",
    "VoiceProfile",
    "MusicGenre",
    "GeneratedAudio",
    "TranscriptionResult",
    "ScreenVisionPipeline",
    "ScreenVisionElement",
    "ScreenVisualDifference",
    "UnifiedMultimodalEngine",
    "MediaPackageBundle",
]
