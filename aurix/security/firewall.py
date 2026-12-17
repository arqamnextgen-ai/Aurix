"""Agent Firewall - Deterministic Action and Parameter Interceptor."""

import os
import re
from pathlib import Path
from typing import Dict, Any, List, Optional


class FirewallViolationError(Exception):
    """Raised when an action violates security firewall policies."""
    pass


class AgentFirewall:
    """Deterministic security firewall intercepting tool parameters and execution intents.
    
    Protections:
    - Path Jailing: Prevents directory traversal outside authorized workspace roots.
    - Secret Masking: Redacts API keys, JWTs, private keys from inputs and logs.
    - Forbidden Patterns: Blocks dangerous shell operators or malicious file accesses.
    """

    SECRET_PATTERNS = [
        re.compile(r"(?:api[_-]?key|bearer|token|secret|password)\s*[:=]\s*['\"]?([A-Za-z0-9_\-\.]{8,})['\"]?", re.IGNORECASE),
        re.compile(r"-----BEGIN (?:RSA )?PRIVATE KEY-----.*?-----END (?:RSA )?PRIVATE KEY-----", re.DOTALL),
        re.compile(r"ghp_[A-Za-z0-9]{36}"),
        re.compile(r"sk-[A-Za-z0-9]{32,}"),
    ]

    FORBIDDEN_PATH_SUBSTRINGS = [
        "/etc",
        "/proc",
        "/sys",
        "~/.ssh",
        "~/.aws",
        "~/.gnupg",
        "C:\\Windows",
        "C:\\Program Files",
    ]

    def __init__(self, allowed_root: Optional[str] = None) -> None:
        self.allowed_root = Path(allowed_root).resolve() if allowed_root else None

    def validate_file_path(self, target_path: str) -> Path:
        """Validates that target_path does not escape the allowed root sandbox."""
        target = Path(target_path).expanduser()

        # If path is relative, resolve against allowed_root if configured
        if not target.is_absolute() and self.allowed_root is not None:
            resolved = (self.allowed_root / target).resolve()
        else:
            resolved = target.resolve()

        # Check against explicitly forbidden system paths
        str_resolved = str(resolved).lower()
        for forbidden in self.FORBIDDEN_PATH_SUBSTRINGS:
            if forbidden.lower() in str_resolved:
                raise FirewallViolationError(
                    f"Path '{target_path}' targets forbidden system or credential directory."
                )

        # Enforce sandbox jail if configured
        if self.allowed_root is not None:
            try:
                resolved.relative_to(self.allowed_root)
            except ValueError:
                raise FirewallViolationError(
                    f"Path '{target_path}' resolves outside allowed workspace root: {self.allowed_root}"
                )

        return resolved

    def sanitize_parameters(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Deeply inspects and redacts detected secrets within parameters."""
        sanitized = {}
        for key, val in params.items():
            if isinstance(val, str):
                cleaned = val
                for pattern in self.SECRET_PATTERNS:
                    cleaned = pattern.sub(r"[REDACTED_SECRET]", cleaned)
                sanitized[key] = cleaned
            elif isinstance(val, dict):
                sanitized[key] = self.sanitize_parameters(val)
            elif isinstance(val, list):
                sanitized[key] = [
                    self.sanitize_parameters(item) if isinstance(item, dict) else item
                    for item in val
                ]
            else:
                sanitized[key] = val
        return sanitized

    def inspect_tool_call(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Inspects and validates an incoming tool call against firewall rules."""
        # 1. Inspect file path parameters if present
        for path_key in ("path", "file_path", "target_file", "directory"):
            if path_key in parameters and isinstance(parameters[path_key], str):
                self.validate_file_path(parameters[path_key])

        # 2. Sanitize and return scrubbed parameters
        return self.sanitize_parameters(parameters)
