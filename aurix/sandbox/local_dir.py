"""Local Directory Sandbox Implementation."""

import shutil
import tempfile
from pathlib import Path
from typing import Optional
from aurix.sandbox.base import BaseSandbox
from aurix.security.firewall import FirewallViolationError


class LocalDirectorySandbox(BaseSandbox):
    """Jails file and process operations to a specific local directory."""

    def __init__(self, directory_path: Optional[str] = None, is_ephemeral: bool = False) -> None:
        if directory_path:
            self._root = Path(directory_path).resolve()
            self._root.mkdir(parents=True, exist_ok=True)
            self._is_ephemeral = False
        else:
            self._root = Path(tempfile.mkdtemp(prefix="aurix_sandbox_")).resolve()
            self._is_ephemeral = True

    @property
    def root_path(self) -> Path:
        return self._root

    def resolve_path(self, relative_or_absolute: str) -> Path:
        """Resolves target path, guaranteeing it remains inside the sandbox root."""
        target = Path(relative_or_absolute)
        if not target.is_absolute():
            resolved = (self._root / target).resolve()
        else:
            resolved = target.resolve()

        try:
            resolved.relative_to(self._root)
        except ValueError:
            raise FirewallViolationError(
                f"Path traversal detected: '{relative_or_absolute}' escapes sandbox root '{self._root}'"
            )

        return resolved

    def cleanup(self) -> None:
        """Removes the directory if marked as ephemeral."""
        if self._is_ephemeral and self._root.exists():
            shutil.rmtree(self._root, ignore_errors=True)
