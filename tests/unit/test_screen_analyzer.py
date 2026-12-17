"""Unit tests for aurix.devices.screen."""

from aurix.devices.screen import (
    ScreenCoordinate,
    UIElement,
    UIElementType,
    ScreenState,
    ScreenAnalyzer,
)


def test_screen_coordinate_center_calculation():
    # Element occupying top-left 10% of 1920x1080 display
    coord = ScreenCoordinate(x=0.0, y=0.0, width=0.1, height=0.1)
    cx, cy = coord.center((1920, 1080))

    # Center should be at (5% of 1920, 5% of 1080) = (96, 54)
    assert cx == 96
    assert cy == 54


def test_screen_analyzer_label_resolution():
    analyzer = ScreenAnalyzer()
    btn = UIElement(
        element_id="btn_submit",
        element_type=UIElementType.BUTTON,
        label="Submit Order",
        bbox=ScreenCoordinate(x=0.4, y=0.5, width=0.2, height=0.05),
    )
    inp = UIElement(
        element_id="input_user",
        element_type=UIElementType.TEXT_INPUT,
        label="Username",
        bbox=ScreenCoordinate(x=0.4, y=0.4, width=0.2, height=0.05),
    )

    state = ScreenState(active_window="Checkout App", elements=[btn, inp])

    # Find element by fuzzy label
    found = analyzer.find_element_by_label(state, "submit")
    assert found is not None
    assert found.element_id == "btn_submit"

    # Resolve click target coordinates
    click_target = analyzer.resolve_click_target(state, "Submit Order")
    assert click_target is not None
    assert isinstance(click_target, tuple)
    assert len(click_target) == 2
