"""Base Sandbox Interfaces for Aurix."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Any, Optional


class BaseSandbox(ABC):
    """Abstract interface for execution sandboxes."""

    @property
    @abstractmethod
    def root_path(self) -> Path:
        """The root directory of the sandbox."""
        pass

    @abstractmethod
    def resolve_path(self, relative_or_absolute: str) -> Path:
        """Resolves a path ensuring it stays strictly inside the sandbox root."""
        pass

    @abstractmethod
    def cleanup(self) -> None:
        """Cleans up ephemeral resources."""
        pass
