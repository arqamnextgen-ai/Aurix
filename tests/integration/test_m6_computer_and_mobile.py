"""Integration test for Milestone 6: Computer, Browser & Mobile Control Subsystem."""

from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest
from aurix.tools.desktop_tool import DesktopGUITool
from aurix.tools.mobile_tool import MobileControlTool
from aurix.devices.screen import ScreenAnalyzer, ScreenState, UIElement, UIElementType, ScreenCoordinate


def test_m6_computer_and_mobile_gateway_integration():
    gateway = UniversalToolGateway()

    # 1. Register Desktop and Mobile tools
    desktop_tool = DesktopGUITool()
    mobile_tool = MobileControlTool()

    gateway.register_tool(desktop_tool)
    gateway.register_tool(mobile_tool)

    assert "desktop_gui" in gateway.registry.list_tools()
    assert "mobile_control" in gateway.registry.list_tools()

    # 2. Screen coordinate resolution
    analyzer = ScreenAnalyzer()
    login_btn = UIElement(
        element_id="btn_login",
        element_type=UIElementType.BUTTON,
        label="Log In",
        bbox=ScreenCoordinate(x=0.5, y=0.5, width=0.1, height=0.05),
    )
    screen = ScreenState(active_window="Enterprise Portal", elements=[login_btn])
    target_xy = analyzer.resolve_click_target(screen, "Log In")
    assert target_xy is not None
    click_x, click_y = target_xy

    # 3. Execute Desktop GUI action (RiskTier.HIGH requires approval queue)
    req_gui = ToolRequest(
        tool_name="desktop_gui",
        arguments={"action": "CLICK", "x": click_x, "y": click_y},
        caller_agent_id="computer-use-agent",
    )
    res_blocked = gateway.execute_request(req_gui)
    assert res_blocked.success is False
    assert "requires human approval" in res_blocked.error

    approval_id = res_blocked.metadata.get("approval_id")
    gateway.approval_queue.approve(approval_id, approver_id="human_supervisor")
    req_gui.metadata["override_approval_request_id"] = approval_id

    # Approved execution
    res_gui_approved = gateway.execute_request(req_gui)
    assert res_gui_approved.success is True
    assert "Clicked at" in res_gui_approved.output

    # 4. Execute Mobile Action (RiskTier.MEDIUM passes directly)
    req_mobile = ToolRequest(
        tool_name="mobile_control",
        arguments={"action": "LAUNCH_APP", "package_name": "com.aurix.companion"},
        caller_agent_id="mobile-agent",
    )
    res_mobile = gateway.execute_request(req_mobile)
    assert res_mobile.success is True
    assert "Launched application" in res_mobile.output

    # 5. Verify Cryptographic SHA-256 Audit Trail
    chain = gateway.audit_trail.get_chain()
    desktop_entries = [e for e in chain if e.target == "desktop_gui"]
    mobile_entries = [e for e in chain if e.target == "mobile_control"]

    assert len(desktop_entries) >= 1
    assert len(mobile_entries) >= 1
    assert gateway.audit_trail.verify_chain_integrity() is True
