"""Credential Vault - Secure Ephemeral Token and Secret Isolation for Aurix.

Ensures raw credentials and tokens never leak into model prompts or normal logs.
Tools interact with opaque credential handles (e.g. 'auth_handle://github_token')
which are only resolved within authorized execution environments.
"""

import uuid
import re
from typing import Dict, Any, Optional, Set, List
from pydantic import BaseModel, Field


class VaultSecret(BaseModel):
    """Metadata and content for a stored secret."""
    handle: str
    name: str
    service: str
    secret_value: str
    allowed_agents: Set[str] = Field(default_factory=set)  # Empty means all authorized agents
    allowed_tools: Set[str] = Field(default_factory=set)   # Empty means all authorized tools
    metadata: Dict[str, Any] = Field(default_factory=dict)


class CredentialVault:
    """Manages secret credentials, issuing opaque handles and enforcing resolution policies."""

    def __init__(self) -> None:
        self._secrets: Dict[str, VaultSecret] = {}  # handle -> VaultSecret
        self._name_to_handle: Dict[str, str] = {}    # name -> handle

    def store_secret(
        self,
        name: str,
        service: str,
        secret_value: str,
        allowed_agents: Optional[List[str]] = None,
        allowed_tools: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Stores a secret value and returns an opaque handle.
        
        Args:
            name: Human-readable name for the credential (e.g. 'github_pat').
            service: Target service (e.g. 'github', 'openai').
            secret_value: Raw secret token or password.
            allowed_agents: List of agent IDs authorized to resolve this secret.
            allowed_tools: List of tool names authorized to resolve this secret.
            metadata: Optional additional metadata.
            
        Returns:
            Opaque handle string (e.g. 'auth_handle://github/a1b2c3d4').
        """
        token_id = uuid.uuid4().hex[:12]
        handle = f"auth_handle://{service}/{token_id}"
        
        vault_entry = VaultSecret(
            handle=handle,
            name=name,
            service=service,
            secret_value=secret_value,
            allowed_agents=set(allowed_agents or []),
            allowed_tools=set(allowed_tools or []),
            metadata=metadata or {},
        )
        
        self._secrets[handle] = vault_entry
        self._name_to_handle[name] = handle
        return handle

    def get_handle(self, name: str) -> Optional[str]:
        """Retrieves handle by name."""
        return self._name_to_handle.get(name)

    def resolve_secret(
        self,
        handle: str,
        caller_agent_id: Optional[str] = None,
        caller_tool_name: Optional[str] = None,
    ) -> str:
        """Resolves an opaque handle into the raw secret value.
        
        Enforces agent and tool access restrictions.
        """
        if handle not in self._secrets:
            raise KeyError(f"Credential handle '{handle}' not found in vault.")

        secret = self._secrets[handle]

        # Check agent authorization if scoped
        if secret.allowed_agents and caller_agent_id:
            if caller_agent_id not in secret.allowed_agents:
                raise PermissionError(
                    f"Agent '{caller_agent_id}' is not authorized to resolve credential '{handle}'."
                )

        # Check tool authorization if scoped
        if secret.allowed_tools and caller_tool_name:
            if caller_tool_name not in secret.allowed_tools:
                raise PermissionError(
                    f"Tool '{caller_tool_name}' is not authorized to resolve credential '{handle}'."
                )

        return secret.secret_value

    def mask_text(self, text: str) -> str:
        """Sanitizes text by replacing any stored raw secrets with redacted markers."""
        sanitized = text
        for entry in self._secrets.values():
            if entry.secret_value and len(entry.secret_value) >= 4:
                sanitized = sanitized.replace(entry.secret_value, f"[REDACTED_SECRET:{entry.service}]")
        return sanitized

    def revoke_secret(self, handle: str) -> bool:
        """Permanently revokes a stored secret."""
        if handle in self._secrets:
            entry = self._secrets.pop(handle)
            self._name_to_handle.pop(entry.name, None)
            return True
        return False

    def list_handles(self) -> List[Dict[str, Any]]:
        """Returns non-sensitive metadata for all stored secrets."""
        return [
            {
                "handle": s.handle,
                "name": s.name,
                "service": s.service,
                "allowed_agents": list(s.allowed_agents),
                "allowed_tools": list(s.allowed_tools),
            }
            for s in self._secrets.values()
        ]
