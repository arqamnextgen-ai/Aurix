"""Base Memory Interfaces for Aurix."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class BaseMemory(ABC):
    """Abstract interface for memory stores."""

    @abstractmethod
    def store(self, key: str, value: Any) -> None:
        """Stores a key-value item."""
        pass

    @abstractmethod
    def retrieve(self, key: str) -> Optional[Any]:
        """Retrieves a value by key."""
        pass

    @abstractmethod
    def clear(self) -> None:
        """Clears all stored entries."""
        pass

    @abstractmethod
    def dump_all(self) -> Dict[str, Any]:
        """Returns snapshot of current memory contents."""
        pass
