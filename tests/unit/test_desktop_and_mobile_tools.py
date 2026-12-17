"""Unit tests for DesktopGUITool and MobileControlTool."""

from aurix.tools.desktop_tool import DesktopGUITool
from aurix.tools.mobile_tool import MobileControlTool
from aurix.security.risk_tiers import RiskTier


def test_desktop_gui_tool_execution_and_dry_run():
    tool = DesktopGUITool()
    assert tool.name == "desktop_gui"
    assert tool.risk_tier == RiskTier.HIGH

    # Live virtual click
    res = tool.execute(action="CLICK", x=300, y=150)
    assert res.success is True
    assert "Clicked at (300, 150)" in res.output

    # Dry run
    dry = tool.dry_run(action="CLICK", x=300, y=150)
    assert dry.dry_run is True
    assert "[DRY_RUN]" in dry.output


def test_mobile_control_tool_execution_and_dry_run():
    tool = MobileControlTool()
    assert tool.name == "mobile_control"
    assert tool.risk_tier == RiskTier.MEDIUM

    # Live virtual launch
    res = tool.execute(action="LAUNCH_APP", package_name="org.sample.calculator")
    assert res.success is True
    assert "Launched application" in res.output

    # Dry run
    dry = tool.dry_run(action="LAUNCH_APP", package_name="org.sample.calculator")
    assert dry.dry_run is True
    assert "[DRY_RUN]" in dry.output
