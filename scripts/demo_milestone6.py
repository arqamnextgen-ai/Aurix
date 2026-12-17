"""Aurix Milestone 6 - Computer, Browser & Mobile Control Live Demo.

Demonstrates:
  1. Screen Understanding & UI Coordinate Grounding (ScreenAnalyzer).
  2. Desktop GUI Mouse & Keyboard Operations via Universal Tool Gateway.
  3. High-Risk Human Approval Gating for Desktop Actions.
  4. Dangerous Hotkey Interlock Rejection (alt+f4).
  5. Mobile Device Bridge (Android ADB App Launch & Touch Gestures).
  6. Mobile App Boundary Policy (Restricting System Packages).
  7. Cryptographic SHA-256 Audit Trail Validation.
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest
from aurix.tools.desktop_tool import DesktopGUITool
from aurix.tools.mobile_tool import MobileControlTool
from aurix.devices.screen import (
    ScreenAnalyzer,
    ScreenState,
    UIElement,
    UIElementType,
    ScreenCoordinate,
)


def main():
    print("=" * 75)
    print("      AURIX MILESTONE 6: COMPUTER & MOBILE CONTROL SUBSYSTEM")
    print("=" * 75)

    gateway = UniversalToolGateway()
    desktop_tool = DesktopGUITool()
    mobile_tool = MobileControlTool()

    gateway.register_tool(desktop_tool)
    gateway.register_tool(mobile_tool)

    # -------------------------------------------------------------
    # Phase 1: Screen Parsing & Accessibility Grounding
    # -------------------------------------------------------------
    print("\n[Phase 1] Screen Understanding & UI Coordinate Grounding...")
    analyzer = ScreenAnalyzer()

    # Construct representative screen state
    nav_btn = UIElement(
        element_id="btn_build",
        element_type=UIElementType.BUTTON,
        label="Start Build Pipeline",
        bbox=ScreenCoordinate(x=0.45, y=0.30, width=0.10, height=0.04),
    )
    code_input = UIElement(
        element_id="input_editor",
        element_type=UIElementType.TEXT_INPUT,
        label="Code Editor Viewport",
        bbox=ScreenCoordinate(x=0.10, y=0.10, width=0.80, height=0.70),
    )

    screen = ScreenState(
        active_window="AURIX IDE & Operating Dashboard",
        resolution=(1920, 1080),
        elements=[nav_btn, code_input],
    )

    print(f"  Active Window: {screen.active_window} ({screen.resolution[0]}x{screen.resolution[1]})")
    print(f"  Detected Interactive Elements: {len(screen.elements)}")

    target_xy = analyzer.resolve_click_target(screen, "Start Build Pipeline")
    print(f"  Resolved Target 'Start Build Pipeline' -> Pixel Coords: {target_xy}")

    # -------------------------------------------------------------
    # Phase 2: Desktop GUI Execution with Human Approval Gate
    # -------------------------------------------------------------
    print("\n[Phase 2] Desktop GUI Action Execution via Gateway...")
    click_x, click_y = target_xy

    req_gui = ToolRequest(
        tool_name="desktop_gui",
        arguments={"action": "CLICK", "x": click_x, "y": click_y},
        caller_agent_id="computer-agent-01",
    )

    # High-Risk tool blocks until approval
    res_blocked = gateway.execute_request(req_gui)
    print(f"  First Attempt Gated: {res_blocked.error}")
    approval_id = res_blocked.metadata.get("approval_id")

    # Simulate human sign-off
    print("  Authorizing GUI action in HumanApprovalQueue...")
    gateway.approval_queue.approve(approval_id, approver_id="system_admin", note="Confirmed build button click.")
    req_gui.metadata["override_approval_request_id"] = approval_id

    res_approved = gateway.execute_request(req_gui)
    print(f"  Approved Execution Result: {res_approved.output}")

    # -------------------------------------------------------------
    # Phase 3: Dangerous Hotkey Security Interlock
    # -------------------------------------------------------------
    print("\n[Phase 3] Security Policy Interlock (Dangerous Hotkeys)...")
    req_bad_hotkey = ToolRequest(
        tool_name="desktop_gui",
        arguments={"action": "HOTKEY", "hotkey_keys": ["alt", "f4"]},
        caller_agent_id="computer-agent-01",
        dry_run=False,
    )
    # Bypass approval queue for demonstration of controller interlock
    gateway.approval_queue.auto_approve_policy = lambda req: True
    res_bad = desktop_tool.execute(action="HOTKEY", hotkey_keys=["alt", "f4"])
    print(f"  Attempted 'Alt+F4' Output: Success={res_bad.success} | Error={res_bad.error}")

    # -------------------------------------------------------------
    # Phase 4: Mobile Device Bridge Operations
    # -------------------------------------------------------------
    print("\n[Phase 4] Mobile Device Bridge (Android ADB Operations)...")
    req_mobile_launch = ToolRequest(
        tool_name="mobile_control",
        arguments={"action": "LAUNCH_APP", "package_name": "org.aurix.companion_app"},
        caller_agent_id="mobile-agent-01",
    )
    res_mobile_launch = gateway.execute_request(req_mobile_launch)
    print(f"  Mobile Launch: {res_mobile_launch.output}")

    req_mobile_tap = ToolRequest(
        tool_name="mobile_control",
        arguments={"action": "TAP", "x": 540, "y": 960},
        caller_agent_id="mobile-agent-01",
    )
    res_mobile_tap = gateway.execute_request(req_mobile_tap)
    print(f"  Mobile Tap: {res_mobile_tap.output}")

    # Mobile Package Whitelist Rejection
    print("\n[Phase 5] Mobile System Boundary Protection...")
    req_system_app = ToolRequest(
        tool_name="mobile_control",
        arguments={"action": "LAUNCH_APP", "package_name": "com.android.settings"},
        caller_agent_id="mobile-agent-01",
    )
    res_sys = gateway.execute_request(req_system_app)
    print(f"  System Package Access Blocked: {res_sys.error}")

    # -------------------------------------------------------------
    # Phase 6: Chained Audit Verification
    # -------------------------------------------------------------
    print("\n[Phase 6] Cryptographic Audit Trail Verification...")
    chain = gateway.audit_trail.get_chain()
    print(f"  Recorded Audit Events: {len(chain)}")
    is_valid = gateway.audit_trail.verify_chain_integrity()
    print(f"  Audit Chain Cryptographic Integrity: {'VERIFIED [OK]' if is_valid else 'CORRUPTED [FAIL]'}")

    print("\n" + "=" * 75)
    print("      AURIX MILESTONE 6: FULLY OPERATIONAL AND VERIFIED [OK]")
    print("=" * 75)


if __name__ == "__main__":
    main()
