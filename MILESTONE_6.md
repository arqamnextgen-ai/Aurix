# AURIX MILESTONE 6: COMPUTER, BROWSER & MOBILE CONTROL SUBSYSTEM

> **Computer & Mobile Intelligence**: OS Accessibility element tree parsing, normalized coordinate grounding, policy-gated desktop mouse & keyboard execution, dangerous hotkey interlocks, Android ADB mobile device bridge, and app boundary sandboxing.

---

## 1. Overview & Execution Architecture

Milestone 6 equips Aurix with **governed interaction capabilities across local desktop environments and connected mobile devices**:

```
                       ┌─────────────────────────┐
                       │  High-Level User Intent │
                       └────────────┬────────────┘
                                    │
                                    ▼
       ┌────────────────────────────────────────────────────────┐
       │              SCREEN UNDERSTANDING LAYER                │
       │  • ScreenAnalyzer: Accessibility & Widget Parsing      │
       │  • UIElement Detection: BUTTON, INPUT, WINDOW, LABELS  │
       │  • Normalized (0.0 - 1.0) to Absolute Pixel Grounding  │
       └────────────────────────────┬───────────────────────────┘
                                    │
                                    ▼
       ┌────────────────────────────────────────────────────────┐
       │               UNIVERSAL TOOL GATEWAY                   │
       │  • Risk Tier Classification (HIGH for Desktop GUI)     │
       │  • Human Approval Queue Gating                         │
       │  • AgentFirewall Hotkey Interlocks (Blocks Alt+F4)     │
       └──────────────┬──────────────────────────┬──────────────┘
                      │                          │
                      ▼                          ▼
       ┌────────────────────────┐      ┌────────────────────────┐
       │   DESKTOP CONTROLLER   │      │  MOBILE DEVICE BRIDGE  │
       │  • Click, Type, Drag   │      │  • Android ADB Bridge  │
       │  • Window Operations   │      │  • Gestures (Tap/Swipe)│
       │  • Virtual/Live Runner │      │  • App Package Sandbox │
       └────────────────────────┘      └────────────────────────┘
                      │                          │
                      └─────────────┬────────────┘
                                    │
                                    ▼
                   ┌──────────────────────────────────┐
                   │    SHA-256 Chained Audit Trail   │
                   │    Integrity: VERIFIED [OK]      │
                   └──────────────────────────────────┘
```

---

## 2. Key Subsystems Implemented

### 2.1 Screen Understanding & Coordinate Grounding (`aurix.devices.screen`)
- **`ScreenCoordinate`**: Normalized coordinate space $(x, y, w, h) \in [0.0, 1.0]$ with `center(res)` translation to absolute hardware pixels.
- **`UIElement` & `ScreenState`**: Captures active windows, controls, focus states, and labels.
- **`ScreenAnalyzer`**: Resolves natural language targets (e.g. *"Start Build Pipeline"*) to exact click coordinates.

### 2.2 Desktop GUI Controller (`aurix.devices.desktop_controller`)
- **`DesktopController`**: High-level executor for mouse clicks, text typing, key presses, and hotkeys.
- **Device Capability Gating**: Strictly verifies `DeviceCapability.DESKTOP_GUI` on the calling `DeviceSession`.
- **Security Interlocks**: Automatically rejects destructive hotkeys (`alt+f4`, `ctrl+alt+del`).

### 2.3 Mobile Device Bridge (`aurix.devices.mobile_bridge`)
- **`MobileDeviceBridge`**: Standardized interface for Android ADB and iOS simulators.
- **Supported Primitives**: `TAP`, `SWIPE`, `TYPE_TEXT`, `LAUNCH_APP`, `SCREEN_CAPTURE`.
- **Package Sandboxing**: Rejects interaction with forbidden system apps (`com.android.settings`, etc.) and enforces whitelist boundaries.

### 2.4 Tool Adapters for Universal Tool Gateway
- **`DesktopGUITool`** (`aurix.tools.desktop_tool`): Classified as `RiskTier.HIGH`, gated by `HumanApprovalQueue`.
- **`MobileControlTool`** (`aurix.tools.mobile_tool`): Classified as `RiskTier.MEDIUM`.

---

## 3. Automated Verification

- **85 Automated Tests Passing** (`pytest -v`):
  - `tests/unit/test_screen_analyzer.py` (Coordinate math, label matching, target resolution)
  - `tests/unit/test_desktop_controller.py` (Mouse/keyboard operations, hotkey interlock, capability checks)
  - `tests/unit/test_mobile_bridge.py` (App lifecycle, gestures, system package rejection)
  - `tests/unit/test_desktop_and_mobile_tools.py` (Execution contracts and dry-run modes)
  - `tests/integration/test_m6_computer_and_mobile.py` (Gateway routing, approval gating, mobile execution, and audit chain verification)
  - All 75 previous tests for M0 through M5 remain 100% green.

- **Live End-to-End Demo**:
  ```bash
  python scripts/demo_milestone6.py
  ```
