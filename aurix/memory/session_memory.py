"""Session Memory for Aurix Core."""

from typing import Any, Dict, Optional
from aurix.memory.base import BaseMemory


class SessionMemory(BaseMemory):
    """Retains context across task lifecycles within an active session."""

    def __init__(self, session_id: str) -> None:
        self.session_id = session_id
        self._store: Dict[str, Any] = {}

    def store(self, key: str, value: Any) -> None:
        self._store[key] = value

    def retrieve(self, key: str) -> Optional[Any]:
        return self._store.get(key)

    def clear(self) -> None:
        self._store.clear()

    def dump_all(self) -> Dict[str, Any]:
        return dict(self._store)
