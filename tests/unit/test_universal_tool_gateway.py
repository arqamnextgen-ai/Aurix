"""Unit tests for aurix.tools.gateway (Universal Tool Gateway)."""

import pytest
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import BaseTool, ToolResult, ToolRequest
from aurix.security.risk_tiers import RiskTier
from aurix.security.approval_queue import ApprovalStatus


class DummyReadTool(BaseTool):
    name = "dummy_read"
    description = "Reads dummy data"
    risk_tier = RiskTier.LOW

    def execute(self, path: str = "test.txt", **kwargs):
        return ToolResult(success=True, output=f"Read contents of {path}")


class DummyDeployTool(BaseTool):
    name = "dummy_deploy"
    description = "Deploys application to production"
    risk_tier = RiskTier.HIGH

    def execute(self, env: str = "prod", **kwargs):
        return ToolResult(success=True, output=f"Deployed to {env}")


def test_gateway_normal_execution():
    gateway = UniversalToolGateway()
    gateway.register_tool(DummyReadTool())

    req = ToolRequest(tool_name="dummy_read", arguments={"path": "info.txt"})
    result = gateway.execute_request(req)

    assert result.success is True
    assert "Read contents of info.txt" in result.output
    assert result.dry_run is False
    assert result.execution_time_ms >= 0


def test_gateway_dry_run_execution():
    gateway = UniversalToolGateway()
    gateway.register_tool(DummyDeployTool())

    req = ToolRequest(tool_name="dummy_deploy", arguments={"env": "prod"}, dry_run=True)
    result = gateway.execute_request(req)

    assert result.success is True
    assert result.dry_run is True
    assert "[DRY_RUN_SIMULATION]" in result.output


def test_gateway_approval_flow_for_high_risk():
    gateway = UniversalToolGateway()
    gateway.register_tool(DummyDeployTool())

    req = ToolRequest(tool_name="dummy_deploy", arguments={"env": "production"})
    # First execution without prior approval should block
    result = gateway.execute_request(req)
    assert result.success is False
    assert "requires human approval" in result.error
    assert result.metadata["status"] == "APPROVAL_REQUIRED"

    approval_id = result.metadata["approval_id"]

    # Approve the request in the queue
    gateway.approval_queue.approve(approval_id, approver_id="admin_user")

    # Pass approved request ID in metadata for execution
    req.metadata["override_approval_request_id"] = approval_id

    # Second execution after approval should succeed
    approved_result = gateway.execute_request(req)
    assert approved_result.success is True
    assert "Deployed to production" in approved_result.output



def test_gateway_credential_handle_resolution():
    gateway = UniversalToolGateway()

    class SecretConsumerTool(BaseTool):
        name = "secret_consumer"
        description = "Consumes secret token"
        risk_tier = RiskTier.LOW

        def execute(self, token: str, **kwargs):
            return ToolResult(success=True, output=f"Used secret token: {token}")

    gateway.register_tool(SecretConsumerTool())
    handle = gateway.credential_vault.store_secret(
        name="test_api_key",
        service="service_x",
        secret_value="REAL_SECRET_TOKEN_999",
    )

    req = ToolRequest(tool_name="secret_consumer", arguments={"token": handle})
    result = gateway.execute_request(req)

    assert result.success is True
    # The secret was used inside the tool, but output was automatically masked!
    assert "REAL_SECRET_TOKEN_999" not in result.output
    assert "[REDACTED_SECRET:service_x]" in result.output
