"""Aurix Milestone 2 - Universal Tool Gateway & Ecosystem Live Demo.

Demonstrates:
  1. Zero-Leak Credential Vault handle creation and masking.
  2. Universal Tool Gateway standardized contracts.
  3. Safe Dry-Run emulation.
  4. Human Approval Queue gating for High-Risk operations.
  5. Dynamic MCP (Model Context Protocol) tool discovery and execution.
  6. Sandboxed Browser navigation with domain policy enforcement.
  7. Structured Document generation (Markdown & JSON).
  8. DeviceSession enrollment and fleet capability query.
  9. Cryptographic SHA-256 chained audit trail verification.
"""

import sys
import json
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import BaseTool, ToolRequest, ToolResult
from aurix.tools.mcp_client import MCPClient, MockMCPTransport
from aurix.tools.browser_tool import BrowserTool, BrowserPolicy
from aurix.tools.doc_tools import DocProcessorTool, DocumentFormat
from aurix.devices.session import DeviceRegistry, DeviceCapability, DeviceStatus
from aurix.security.risk_tiers import RiskTier
from aurix.security.approval_queue import ApprovalStatus


class ProductionDeployTool(BaseTool):
    """Simulated high-risk deploy tool."""
    name = "prod_deploy"
    description = "Deploys code artifacts to production cluster."
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def execute(self, cluster: str, release_tag: str, **kwargs):
        return ToolResult(
            success=True,
            output=f"Successfully deployed release '{release_tag}' to cluster '{cluster}'.",
            metadata={"cluster": cluster, "release_tag": release_tag},
        )


def main():
    print("=" * 70)
    print("      AURIX MILESTONE 2: UNIVERSAL TOOL GATEWAY & ECOSYSTEM")
    print("=" * 70)

    gateway = UniversalToolGateway()

    # Step 1: Credential Vault
    print("\n[Phase 1] Storing Secrets in Isolated Credential Vault...")
    raw_secret = "ghp_aurixSecretProductionToken99887766"
    handle = gateway.credential_vault.store_secret(
        name="github_pat",
        service="github",
        secret_value=raw_secret,
        allowed_agents=["aurix-core-agent"],
        allowed_tools=["prod_deploy"],
    )
    print(f"  Generated Opaque Handle: {handle}")
    print(f"  Raw secret never exposed to prompts or logs.")

    # Step 2: Register Native, Browser, Doc, and MCP Tools
    print("\n[Phase 2] Registering Tools in Universal Tool Gateway...")
    gateway.register_tool(ProductionDeployTool())
    gateway.register_tool(DocProcessorTool())
    gateway.register_tool(BrowserTool(policy=BrowserPolicy(allowed_domains=["github.com", "python.org"])))

    # Discover MCP tools
    mcp_client = MCPClient(MockMCPTransport())
    mcp_tools = mcp_client.discover_tools(risk_tier_mapping={"fetch_documentation": RiskTier.LOW})
    for tool in mcp_tools:
        gateway.register_tool(tool)

    tools = gateway.registry.list_tools()
    print(f"  Available Registered Tools ({len(tools)}): {tools}")

    # Step 3: Dry-Run Emulation
    print("\n[Phase 3] Executing Dry-Run Emulation (Non-Destructive Simulation)...")
    req_dry = ToolRequest(
        tool_name="prod_deploy",
        arguments={"cluster": "us-east-1", "release_tag": "v2.0.0-rc1"},
        dry_run=True,
    )
    res_dry = gateway.execute_request(req_dry)
    print(f"  Dry-Run Output: {res_dry.output}")
    print(f"  Dry-Run Status: {res_dry.dry_run} (Zero Side-Effects)")

    # Step 4: High-Risk Approval Gating
    print("\n[Phase 4] High-Risk Action Approval Gate...")
    req_deploy = ToolRequest(
        tool_name="prod_deploy",
        arguments={"cluster": "us-east-1", "release_tag": "v2.0.0-prod"},
        caller_agent_id="aurix-core-agent",
    )
    res_deploy_blocked = gateway.execute_request(req_deploy)
    print(f"  First Attempt Blocked: {res_deploy_blocked.error}")
    approval_id = res_deploy_blocked.metadata.get("approval_id")
    print(f"  Queued Approval ID: {approval_id}")

    # Human Approval
    print("  Simulating Human Sign-Off by Security Lead...")
    gateway.approval_queue.approve(approval_id, approver_id="security_lead@aurix.org", note="Verified changelog.")
    req_deploy.metadata["override_approval_request_id"] = approval_id

    res_deploy_approved = gateway.execute_request(req_deploy)
    print(f"  Second Attempt Result: {res_deploy_approved.output}")

    # Step 5: Sandboxed Browser Automation
    print("\n[Phase 5] Sandboxed Browser Navigation & Whitelist Check...")
    req_browser = ToolRequest(
        tool_name="browser_automation",
        arguments={"url": "https://github.com/aurix/platform", "action": "NAVIGATE", "take_screenshot": True},
    )
    res_browser = gateway.execute_request(req_browser)
    print(f"  Browser Result: {res_browser.output}")

    # Test Whitelist Rejection
    req_bad_browser = ToolRequest(
        tool_name="browser_automation",
        arguments={"url": "https://unauthorized-domain.com", "action": "NAVIGATE"},
    )
    res_bad_browser = gateway.execute_request(req_bad_browser)
    print(f"  Blocked Unauthorized URL: {res_bad_browser.error}")

    # Step 6: MCP Tool Execution
    print("\n[Phase 6] Invoking External MCP Tool via JSON-RPC Adapter...")
    req_mcp = ToolRequest(
        tool_name="mcp_fetch_documentation",
        arguments={"topic": "Zero-Trust Agent Governance"},
    )
    res_mcp = gateway.execute_request(req_mcp)
    print(f"  MCP Result: {res_mcp.output}")

    # Step 7: Document Processing Tool
    print("\n[Phase 7] Generating Structured Markdown & JSON Artifacts...")
    req_doc = ToolRequest(
        tool_name="doc_processor",
        arguments={
            "action": "GENERATE",
            "doc_format": "MARKDOWN",
            "title": "AURIX Milestone 2 Verification Report",
            "sections": {
                "Executive Summary": "All M2 Universal Tool Gateway contracts verified.",
                "Ecosystem": "MCP, Browser, Credential Vault, and Devices online.",
            },
        },
    )
    res_doc = gateway.execute_request(req_doc)
    print("  Generated Document Preview:\n" + "\n".join(f"    {line}" for line in res_doc.output.splitlines()[:6]))

    # Step 8: Device Session Enrollment
    print("\n[Phase 8] Device Enrollment & Fleet Boundary Inspection...")
    device_reg = DeviceRegistry()
    dev_alpha = device_reg.enroll_device(
        device_id="node-aurix-01",
        hostname="workstation-precision",
        os_name="Windows 11",
        capabilities=[DeviceCapability.TEST_RUNNER, DeviceCapability.BROWSER_AUTOMATION],
    )
    print(f"  Enrolled Device: {dev_alpha.device_id} ({dev_alpha.hostname})")
    print(f"  Status: {dev_alpha.status.value}")
    print(f"  Has BROWSER_AUTOMATION Capability: {dev_alpha.has_capability(DeviceCapability.BROWSER_AUTOMATION)}")
    print(f"  Fleet Capacity: 1/{device_reg.MAX_FLEET_SIZE} enrolled.")

    # Step 9: Audit Trail Cryptographic Integrity Check
    print("\n[Phase 9] Validating Cryptographic SHA-256 Audit Chain...")
    chain = gateway.audit_trail.get_chain()
    print(f"  Total Audit Events Recorded: {len(chain)}")
    for i, entry in enumerate(chain[-3:], start=len(chain) - 2):
        print(f"    [{i}] Action: {entry.action_type:<22} Target: {entry.target:<20} Hash: {entry.entry_hash[:16]}...")

    is_valid = gateway.audit_trail.verify_chain_integrity()
    print(f"  Audit Chain Cryptographic Integrity: {'VERIFIED [OK]' if is_valid else 'CORRUPTED [FAIL]'}")

    print("\n" + "=" * 70)
    print("      AURIX MILESTONE 2: FULLY OPERATIONAL AND VERIFIED")
    print("=" * 70)


if __name__ == "__main__":
    main()
