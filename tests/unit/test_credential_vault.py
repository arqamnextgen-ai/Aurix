"""Unit tests for aurix.security.credential_vault."""

import pytest
from aurix.security.credential_vault import CredentialVault


def test_credential_vault_store_and_resolve():
    vault = CredentialVault()
    handle = vault.store_secret(
        name="gh_token",
        service="github",
        secret_value="ghp_SuperSecretToken1234567890",
        allowed_agents=["dev-agent-1"],
        allowed_tools=["git_push"],
    )

    assert handle.startswith("auth_handle://github/")

    # Authorized resolution
    resolved = vault.resolve_secret(handle, caller_agent_id="dev-agent-1", caller_tool_name="git_push")
    assert resolved == "ghp_SuperSecretToken1234567890"

    # Unauthorized agent resolution
    with pytest.raises(PermissionError):
        vault.resolve_secret(handle, caller_agent_id="rogue-agent", caller_tool_name="git_push")

    # Unauthorized tool resolution
    with pytest.raises(PermissionError):
        vault.resolve_secret(handle, caller_agent_id="dev-agent-1", caller_tool_name="unauthorized_tool")


def test_credential_vault_masking():
    vault = CredentialVault()
    secret = "AIzaSySecretApiKeyForTesting998877"
    vault.store_secret(
        name="google_key",
        service="google",
        secret_value=secret,
    )

    leaked_log = f"Failed to authenticate with key {secret} on remote host."
    sanitized = vault.mask_text(leaked_log)
    assert secret not in sanitized
    assert "[REDACTED_SECRET:google]" in sanitized


def test_credential_vault_revocation():
    vault = CredentialVault()
    handle = vault.store_secret(
        name="temp_key",
        service="temp",
        secret_value="temp12345",
    )
    assert vault.resolve_secret(handle) == "temp12345"

    revoked = vault.revoke_secret(handle)
    assert revoked is True

    with pytest.raises(KeyError):
        vault.resolve_secret(handle)
