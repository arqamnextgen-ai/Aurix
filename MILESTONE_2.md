# AURIX MILESTONE 2: UNIVERSAL TOOL GATEWAY & AUTHORIZED ECOSYSTEM FOUNDATION

> **The Universal Gateway**: Standardized tool execution contracts, Zero-Leak Credential Vault, Model Context Protocol (MCP) Client, Sandboxed Browser Automation, Structured Document Generation, and Device Fleet Session Foundation.

---

## 1. Overview & Architecture

Milestone 2 extends Aurix from isolated local repository tasks (M0/M1) into a governed, extensible tool and environment ecosystem:

```
                       ┌─────────────────────────┐
                       │      Caller Agent       │
                       └────────────┬────────────┘
                                    │ ToolRequest
                                    ▼
       ┌────────────────────────────────────────────────────────┐
       │              UNIVERSAL TOOL GATEWAY                    │
       │  • ToolRequest / ToolResult Standard Contracts         │
       │  • Dry-Run Emulation Mode                              │
       │  • Microsecond Execution Timing                        │
       └────────────────────────────┬───────────────────────────┘
                                    │
                                    ├───────────────────────────┐
                                    │ Authorized                │ High Risk / Denied
                                    ▼                           ▼
                 ┌───────────────────────────────────┐    ┌──────────────────┐
                 │  Agent Firewall & Credential Vault │    │ Human Approval   │
                 │  • Opaque auth_handle:// mapping  │    │ Queue            │
                 │  • Output text masking            │    │ (HIGH/CRITICAL)  │
                 └──────────────────┬────────────────┘    └──────────────────┘
                                    │
    ┌───────────────────────────────┼──────────────────────────────┐
    │                               │                              │
    ▼                               ▼                              ▼
┌──────────────┐            ┌──────────────┐             ┌──────────────────┐
│ Native Tools │            │  MCP Bridge  │             │ Browser Runner   │
│ Git, FS, Cmd │            │ JSON-RPC 2.0 │             │ Sandboxed Headless│
│ DocProcessor │            │ ToolAdapter  │             │ Domain Whitelist │
└──────┬───────┘            └──────┬───────┘             └─────────┬────────┘
       │                           │                               │
       └───────────────────────────┼───────────────────────────────┘
                                   │
                                   ▼
                   ┌──────────────────────────────┐
                   │   Cryptographic Audit Log    │
                   │   SHA-256 Chained Hash Proof │
                   └──────────────────────────────┘
```

---

## 2. Key Subsystems Implemented

### 2.1 Universal Tool Gateway (`aurix.tools.gateway`)
- **Strict Contracts**: `ToolRequest` & `ToolResult` with `request_id`, `caller_agent_id`, `dry_run`, `timeout_seconds`, and execution timing metrics.
- **Dry-Run Emulation**: Allows agents to test high-impact operations without triggering side effects.
- **Human Approval Interceptor**: Integrates seamlessly with `PolicyEngine` and `HumanApprovalQueue` to hold `HIGH`/`CRITICAL` tasks until explicit human sign-off.

### 2.2 Credential Isolation Vault (`aurix.security.credential_vault`)
- **Zero-Leak Handles**: Emits opaque `auth_handle://<service>/<id>` tokens. Real API keys and passwords never enter model prompts or raw terminal logs.
- **Automatic Output Masking**: Automatically detects stored secrets in tool outputs and replaces them with `[REDACTED_SECRET:<service>]`.

### 2.3 Model Context Protocol (MCP) Client (`aurix.tools.mcp_client`)
- Full support for MCP JSON-RPC 2.0 requests (`tools/list`, `tools/call`).
- `MCPToolAdapter` wraps external MCP server tools into native Aurix `BaseTool` instances for use in `TaskDAG` and agents.

### 2.4 Sandboxed Browser Automation (`aurix.tools.browser_tool`)
- `BrowserTool` with strict domain whitelist policy (`allowed_domains`).
- Supports `NAVIGATE`, `EXTRACT_TEXT`, `EXTRACT_LINKS`, `SCREENSHOT`, and `FILL_FORM` primitives.

### 2.5 Document Processing Engine (`aurix.tools.doc_tools`)
- `DocProcessorTool` handles generation and parsing of `MARKDOWN`, `JSON`, `YAML`, and `HTML` documents and reports.

### 2.6 Device Session & Fleet Foundation (`aurix.devices.session`)
- `DeviceSession`, `DeviceCapability`, and `DevicePermission`.
- Enforces fleet size bounds (up to 15 concurrent authorized laptops/nodes) with instant quarantine capability.

---

## 3. Automated Verification

- **42 Automated Tests Passing** (`pytest -v`):
  - `tests/unit/test_universal_tool_gateway.py`
  - `tests/unit/test_credential_vault.py`
  - `tests/unit/test_device_session.py`
  - `tests/unit/test_mcp_client.py`
  - `tests/unit/test_browser_tool.py`
  - `tests/unit/test_doc_tools.py`
  - `tests/integration/test_m2_gateway_integration.py`
  - All existing M0 and M1 tests remain 100% green.

- **Live End-to-End Demo**:
  ```bash
  python scripts/demo_milestone2.py
  ```
