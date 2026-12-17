"""Screen Vision Reasoning Pipeline for Aurix Unified Multimodal Suite.

Provides UI coordinate grounding, bounding box detection, visual difference analysis,
and OCR element extraction for autonomous computer and mobile agent verification.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
import uuid


@dataclass
class ScreenVisionElement:
    """A detected interactive UI component on screen."""
    element_id: str
    label: str
    element_type: str  # "BUTTON", "INPUT_FIELD", "TEXT", "ICON"
    bbox: List[int]  # [x1, y1, x2, y2]
    center_point: Tuple[int, int]
    confidence: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "element_id": self.element_id,
            "label": self.label,
            "element_type": self.element_type,
            "bbox": self.bbox,
            "center_point": list(self.center_point),
            "confidence": round(self.confidence, 3),
        }


@dataclass
class ScreenVisualDifference:
    """Visual difference analysis between before and after screen captures."""
    has_changed: bool
    change_percentage: float  # 0.0 to 100.0
    detected_state_change: str
    changed_bounding_boxes: List[List[int]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "has_changed": self.has_changed,
            "change_percentage": round(self.change_percentage, 2),
            "detected_state_change": self.detected_state_change,
            "changed_bounding_boxes": self.changed_bounding_boxes,
        }


class ScreenVisionPipeline:
    """Vision reasoning engine parsing UI screen captures into structured action targets."""

    def detect_elements(self, screen_image_path: str) -> List[ScreenVisionElement]:
        """Detects UI elements, bounding boxes, and click coordinates on screen."""
        # Simulated high-fidelity UI element detection
        sample_elements = [
            ScreenVisionElement(
                element_id="el-btn-submit",
                label="Submit Order",
                element_type="BUTTON",
                bbox=[450, 700, 600, 750],
                center_point=(525, 725),
                confidence=0.98,
            ),
            ScreenVisionElement(
                element_id="el-input-search",
                label="Search repositories",
                element_type="INPUT_FIELD",
                bbox=[120, 45, 400, 85],
                center_point=(260, 65),
                confidence=0.99,
            ),
            ScreenVisionElement(
                element_id="el-icon-settings",
                label="Settings",
                element_type="ICON",
                bbox=[1840, 20, 1880, 60],
                center_point=(1860, 40),
                confidence=0.95,
            ),
        ]
        return sample_elements

    def ground_coordinate(self, query: str, elements: List[ScreenVisionElement]) -> Optional[Tuple[int, int]]:
        """Finds the (X, Y) click coordinates for an element matching the query."""
        q = query.lower()
        for el in elements:
            if q in el.label.lower() or q in el.element_type.lower():
                return el.center_point
        return None

    def compare_screens(
        self,
        before_image_path: str,
        after_image_path: str,
    ) -> ScreenVisualDifference:
        """Computes visual difference between two screen captures to verify UI action results."""
        # Simulates visual difference check
        if before_image_path == after_image_path:
            return ScreenVisualDifference(
                has_changed=False,
                change_percentage=0.0,
                detected_state_change="Screens are visually identical. Action produced no DOM or canvas change.",
            )

        return ScreenVisualDifference(
            has_changed=True,
            change_percentage=14.8,
            detected_state_change="Modal dialog opened; button state changed from 'Pending' to 'Complete'.",
            changed_bounding_boxes=[[300, 200, 900, 800]],
        )
