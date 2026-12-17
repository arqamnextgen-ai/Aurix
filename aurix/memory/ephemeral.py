"""Ephemeral In-Memory Working Scratchpad."""

from typing import Any, Dict, Optional
from aurix.memory.base import BaseMemory


class EphemeralMemory(BaseMemory):
    """Isolated, in-memory working scratchpad scoped to an agent or single task."""

    def __init__(self, owner_id: str) -> None:
        self.owner_id = owner_id
        self._data: Dict[str, Any] = {}

    def store(self, key: str, value: Any) -> None:
        self._data[key] = value

    def retrieve(self, key: str) -> Optional[Any]:
        return self._data.get(key)

    def clear(self) -> None:
        self._data.clear()

    def dump_all(self) -> Dict[str, Any]:
        return dict(self._data)
