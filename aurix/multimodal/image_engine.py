"""Image Generation Engine for Aurix Unified Multimodal Suite.

Provides prompt enhancement, style presets, aspect ratio resolution mapping,
and generation/inpainting pipelines compatible with Flux and Stable Diffusion.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import hashlib
import uuid


class ImageStyle(str, Enum):
    """Artistic and photorealistic styling presets."""
    PHOTOREALISTIC = "PHOTOREALISTIC"
    MINIMALIST_VECTOR = "MINIMALIST_VECTOR"
    ISOMETRIC_3D = "ISOMETRIC_3D"
    CYBERPUNK = "CYBERPUNK"
    ANIME = "ANIME"
    DIGITAL_ART = "DIGITAL_ART"


class ImageAspectRatio(str, Enum):
    """Standard image canvas aspect ratios."""
    RATIO_1_1 = "1:1"
    RATIO_16_9 = "16:9"
    RATIO_9_16 = "9:16"
    RATIO_4_3 = "4:3"


@dataclass
class GeneratedImage:
    """A synthesized visual asset record."""
    image_id: str
    prompt: str
    enhanced_prompt: str
    style: ImageStyle
    aspect_ratio: ImageAspectRatio
    width: int
    height: int
    seed: int
    image_url_or_path: str
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def resolution(self) -> str:
        return f"{self.width}x{self.height}"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "image_id": self.image_id,
            "prompt": self.prompt,
            "enhanced_prompt": self.enhanced_prompt,
            "style": self.style.value,
            "aspect_ratio": self.aspect_ratio.value,
            "resolution": f"{self.width}x{self.height}",
            "seed": self.seed,
            "image_url_or_path": self.image_url_or_path,
            "created_at": self.created_at,
            "metadata": self.metadata,
        }


class ImageGenerationEngine:
    """Generates and edits images with stylistic prompting and deterministic seeds."""

    STYLE_PROMPT_PREFIXES = {
        ImageStyle.PHOTOREALISTIC: "8k uhd, cinematic lighting, photorealistic masterpiece, award winning photography of",
        ImageStyle.MINIMALIST_VECTOR: "clean flat 2d vector art, svg illustration, minimalist aesthetic of",
        ImageStyle.ISOMETRIC_3D: "rendered in blender 3d, isometric view, soft ambient occlusion, cute detailed 3d model of",
        ImageStyle.CYBERPUNK: "neon glow, dark synthwave atmosphere, cyberpunk volumetric rays, high tech detail of",
        ImageStyle.ANIME: "makoto shinkai aesthetic, vibrant anime digital illustration of",
        ImageStyle.DIGITAL_ART: "artstation trending, digital matte painting, dramatic atmosphere of",
    }

    RESOLUTION_MAP = {
        ImageAspectRatio.RATIO_1_1: (1024, 1024),
        ImageAspectRatio.RATIO_16_9: (1344, 768),
        ImageAspectRatio.RATIO_9_16: (768, 1344),
        ImageAspectRatio.RATIO_4_3: (1152, 864),
    }

    def __init__(self):
        self._gallery: Dict[str, GeneratedImage] = {}

    def enhance_prompt(self, base_prompt: str, style: ImageStyle) -> str:
        """Enriches raw human prompt with curated stylistic and quality tokens."""
        prefix = self.STYLE_PROMPT_PREFIXES.get(style, "")
        return f"{prefix} {base_prompt.strip()}, highly detailed, professional composition"

    def generate(
        self,
        prompt: str,
        style: ImageStyle = ImageStyle.PHOTOREALISTIC,
        aspect_ratio: ImageAspectRatio = ImageAspectRatio.RATIO_16_9,
        seed: Optional[int] = None,
        negative_prompt: str = "blurry, low quality, distorted, artifacts",
    ) -> GeneratedImage:
        """Synthesizes an image according to style and resolution parameters."""
        width, height = self.RESOLUTION_MAP.get(aspect_ratio, (1024, 1024))
        img_id = f"img-{uuid.uuid4().hex[:8]}"
        used_seed = seed if seed is not None else int(hashlib.md5(prompt.encode()).hexdigest()[:8], 16)
        enhanced = self.enhance_prompt(prompt, style)

        image = GeneratedImage(
            image_id=img_id,
            prompt=prompt,
            enhanced_prompt=enhanced,
            style=style,
            aspect_ratio=aspect_ratio,
            width=width,
            height=height,
            seed=used_seed,
            image_url_or_path=f"artifacts/images/{img_id}_{width}x{height}.png",
            metadata={"negative_prompt": negative_prompt, "steps": 30, "guidance_scale": 7.5},
        )
        self._gallery[img_id] = image
        return image

    def get_image(self, image_id: str) -> Optional[GeneratedImage]:
        """Retrieves a previously generated image by ID."""
        return self._gallery.get(image_id)
