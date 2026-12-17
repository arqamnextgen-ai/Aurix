"""Screen Understanding and UI Accessibility Tree Subsystem for Aurix.

Provides normalized coordinate grounding, accessibility element tree parsing,
and visual element localization for authorized desktop and mobile environments.
"""

import math
from enum import Enum
from typing import Dict, Any, List, Optional, Tuple
from pydantic import BaseModel, Field


class UIElementType(str, Enum):
    """Categorization of observable UI controls."""
    BUTTON = "BUTTON"
    TEXT_INPUT = "TEXT_INPUT"
    LABEL = "LABEL"
    CHECKBOX = "CHECKBOX"
    WINDOW = "WINDOW"
    ICON = "ICON"
    MENU_ITEM = "MENU_ITEM"


class ScreenCoordinate(BaseModel):
    """Bounding box with normalized (0.0 to 1.0) and absolute pixel coordinates."""
    x: float  # Top-left x
    y: float  # Top-left y
    width: float
    height: float

    def center(self, screen_res: Tuple[int, int] = (1920, 1080)) -> Tuple[int, int]:
        """Calculates absolute pixel center coordinate for mouse click targeting."""
        cx = (self.x + self.width / 2.0) * screen_res[0]
        cy = (self.y + self.height / 2.0) * screen_res[1]
        return (int(cx), int(cy))


class UIElement(BaseModel):
    """Individual interactive or descriptive UI widget."""
    element_id: str
    element_type: UIElementType
    label: str
    bbox: ScreenCoordinate
    is_clickable: bool = True
    is_focused: bool = False
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ScreenState(BaseModel):
    """Snapshot of active display viewport."""
    active_window: str
    resolution: Tuple[int, int] = (1920, 1080)
    elements: List[UIElement] = Field(default_factory=list)
    screenshot_path: Optional[str] = None


class ScreenAnalyzer:
    """Parses screen representations and resolves high-level target labels to coordinates."""

    def __init__(self, default_resolution: Tuple[int, int] = (1920, 1080)) -> None:
        self.default_resolution = default_resolution

    def find_element_by_label(self, screen_state: ScreenState, label: str) -> Optional[UIElement]:
        """Finds the best matching UI element by case-insensitive fuzzy label."""
        lbl_lower = label.lower().strip()
        for el in screen_state.elements:
            if lbl_lower in el.label.lower():
                return el
        return None

    def find_elements_by_type(self, screen_state: ScreenState, el_type: UIElementType) -> List[UIElement]:
        """Filters all elements of a specific UI type."""
        return [el for el in screen_state.elements if el.element_type == el_type]

    def resolve_click_target(
        self,
        screen_state: ScreenState,
        target_description: str,
    ) -> Optional[Tuple[int, int]]:
        """Resolves target description to absolute pixel (x, y) coordinates."""
        el = self.find_element_by_label(screen_state, target_description)
        if el:
            return el.bbox.center(screen_state.resolution)
        return None
