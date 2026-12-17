"""Persistent Long-Term Memory Subsystem for Aurix.

Retains verified architectural facts, cross-session project knowledge, and
historical bug remediation patterns with keyword and semantic relevance retrieval.
"""

import os
import json
import re
import math
from typing import Dict, Any, List, Optional
from aurix.memory.base import BaseMemory


class MemoryEntry:
    """Single persistent memory item with semantic tags and metadata."""

    def __init__(
        self,
        key: str,
        content: Any,
        category: str = "general",
        tags: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.key = key
        self.content = content
        self.category = category
        self.tags = tags or []
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "key": self.key,
            "content": self.content,
            "category": self.category,
            "tags": self.tags,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MemoryEntry":
        return cls(
            key=data["key"],
            content=data["content"],
            category=data.get("category", "general"),
            tags=data.get("tags", []),
            metadata=data.get("metadata", {}),
        )


class PersistentMemory(BaseMemory):
    """File-backed long-term memory store supporting semantic and keyword search."""

    def __init__(self, persistence_path: Optional[str] = None) -> None:
        self.persistence_path = persistence_path
        self._entries: Dict[str, MemoryEntry] = {}

        if self.persistence_path and os.path.exists(self.persistence_path):
            self._load()

    def store(
        self,
        key: str,
        value: Any,
        category: str = "general",
        tags: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Stores or updates an item in long-term memory."""
        self._entries[key] = MemoryEntry(
            key=key,
            content=value,
            category=category,
            tags=tags or [],
            metadata=metadata or {},
        )
        if self.persistence_path:
            self.persist()

    def retrieve(self, key: str) -> Optional[Any]:
        """Retrieves an item by key."""
        entry = self._entries.get(key)
        return entry.content if entry else None

    def get_entry(self, key: str) -> Optional[MemoryEntry]:
        """Returns the full MemoryEntry object."""
        return self._entries.get(key)

    def search(self, query: str, category: Optional[str] = None, top_k: int = 5) -> List[Dict[str, Any]]:
        """Searches memory entries using term relevance and token overlap scoring."""
        query_tokens = set(re.findall(r"\w+", query.lower()))
        if not query_tokens:
            return []

        scored = []
        for entry in self._entries.values():
            if category and entry.category != category:
                continue

            # Textual representation of entry for scoring
            text_corpus = f"{entry.key} {str(entry.content)} {' '.join(entry.tags)}".lower()
            corpus_tokens = set(re.findall(r"\w+", text_corpus))

            # Calculate token intersection score
            overlap = query_tokens.intersection(corpus_tokens)
            if overlap:
                score = len(overlap) / (math.sqrt(len(query_tokens)) * math.sqrt(len(corpus_tokens)) + 1e-5)
                scored.append((score, entry))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [
            {
                "score": round(s, 3),
                "key": e.key,
                "content": e.content,
                "category": e.category,
                "tags": e.tags,
            }
            for s, e in scored[:top_k]
        ]

    def clear(self) -> None:
        """Clears all entries and updates disk store if configured."""
        self._entries.clear()
        if self.persistence_path and os.path.exists(self.persistence_path):
            self.persist()

    def dump_all(self) -> Dict[str, Any]:
        """Returns snapshot of all keys and values."""
        return {k: e.content for k, e in self._entries.items()}

    def persist(self) -> None:
        """Writes memory state to disk as JSON."""
        if not self.persistence_path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self.persistence_path)), exist_ok=True)
        serialized = {k: e.to_dict() for k, e in self._entries.items()}
        with open(self.persistence_path, "w", encoding="utf-8") as f:
            json.dump(serialized, f, indent=2)

    def _load(self) -> None:
        """Loads entries from disk."""
        try:
            with open(self.persistence_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for k, v in data.items():
                    self._entries[k] = MemoryEntry.from_dict(v)
        except Exception:
            pass
