"""Technology Radar for Aurix Continuous Research.

Maintains categorized radar quadrants and rings (Adopt, Trial, Assess, Hold)
for frontier AI models, agentic frameworks, dev tools, and security advisories.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class RadarRing(str, Enum):
    """Maturity/Adoption rings following standard Technology Radar taxonomy."""
    ADOPT = "ADOPT"       # Strongly proven, recommended for core production workflows
    TRIAL = "TRIAL"       # Promising, evaluated in low-risk sandboxes or pilot projects
    ASSESS = "ASSESS"     # Worth tracking and researching, not yet tested on workloads
    HOLD = "HOLD"         # Deprecated, unsafe, or superseded by better alternatives


class RadarQuadrant(str, Enum):
    """Domain quadrants of technology tracking."""
    MODELS = "MODELS"                         # Frontier LLMs, SLMs, code models, embedding models
    FRAMEWORKS_AND_TOOLS = "FRAMEWORKS_AND_TOOLS" # Agent libraries, compilers, linters, developer SDKs
    DATA_AND_INFRA = "DATA_AND_INFRA"         # Vector stores, memory backends, runtimes, caches
    SECURITY_AND_STANDARDS = "SECURITY_AND_STANDARDS" # CVEs, prompt injection defenses, audit standards


@dataclass
class RadarItem:
    """An individual technology, tool, model, or advisory tracked on the radar."""
    item_id: str
    title: str
    quadrant: RadarQuadrant
    ring: RadarRing
    summary: str
    source_url: str = ""
    benchmark_score: Optional[float] = None
    tags: List[str] = field(default_factory=list)
    confidence: float = 1.0
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    history: List[Dict[str, Any]] = field(default_factory=list)

    def transition_ring(self, new_ring: RadarRing, reason: str) -> None:
        """Transitions this item to a new ring with an audit history entry."""
        old_ring = self.ring
        self.ring = new_ring
        self.updated_at = datetime.now(timezone.utc).isoformat()
        self.history.append({
            "from_ring": old_ring.value,
            "to_ring": new_ring.value,
            "reason": reason,
            "timestamp": self.updated_at,
        })

    def to_dict(self) -> Dict[str, Any]:
        return {
            "item_id": self.item_id,
            "title": self.title,
            "quadrant": self.quadrant.value,
            "ring": self.ring.value,
            "summary": self.summary,
            "source_url": self.source_url,
            "benchmark_score": self.benchmark_score,
            "tags": self.tags,
            "confidence": self.confidence,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "history": self.history,
        }


class TechnologyRadar:
    """Central repository and categorization engine for external technologies and tools."""

    def __init__(self):
        self._items: Dict[str, RadarItem] = {}

    def add_item(self, item: RadarItem) -> RadarItem:
        """Adds a new item to the radar."""
        self._items[item.item_id] = item
        return item

    def get_item(self, item_id: str) -> Optional[RadarItem]:
        """Retrieves an item by its ID."""
        return self._items.get(item_id)

    def get_items_by_quadrant(self, quadrant: RadarQuadrant) -> List[RadarItem]:
        """Returns all items in a specific quadrant."""
        return [item for item in self._items.values() if item.quadrant == quadrant]

    def get_items_by_ring(self, ring: RadarRing) -> List[RadarItem]:
        """Returns all items in a specific ring."""
        return [item for item in self._items.values() if item.ring == ring]

    def search(self, query: str) -> List[RadarItem]:
        """Case-insensitive search over title, summary, and tags."""
        q = query.lower()
        results: List[RadarItem] = []
        for item in self._items.values():
            if (
                q in item.title.lower()
                or q in item.summary.lower()
                or any(q in t.lower() for t in item.tags)
            ):
                results.append(item)
        return results

    def update_ring(self, item_id: str, new_ring: RadarRing, reason: str) -> Optional[RadarItem]:
        """Transitions an item to a different ring."""
        item = self.get_item(item_id)
        if not item:
            return None
        item.transition_ring(new_ring, reason)
        return item

    def get_radar_summary(self) -> Dict[str, Any]:
        """Generates a high-level distribution breakdown of the radar."""
        quadrant_dist = {q.value: 0 for q in RadarQuadrant}
        ring_dist = {r.value: 0 for r in RadarRing}

        for item in self._items.values():
            quadrant_dist[item.quadrant.value] += 1
            ring_dist[item.ring.value] += 1

        return {
            "total_items": len(self._items),
            "quadrant_distribution": quadrant_dist,
            "ring_distribution": ring_dist,
            "items": [item.to_dict() for item in self._items.values()],
        }
