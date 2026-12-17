"""Universal Tool Gateway adapter for Continuous Research & Technology Radar.

Provides governed access to research crawlers, Technology Radar queries/updates,
and candidate model/library benchmark evaluations via the UniversalToolGateway.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.research.radar import TechnologyRadar, RadarItem, RadarRing, RadarQuadrant
from aurix.research.crawlers import ResearchCrawlerAggregator, ResearchSourceType
from aurix.research.evaluator import CandidateBenchmarkPipeline


class TechnologyRadarTool(BaseTool):
    """Tool adapter for external research intelligence, radar queries, and model benchmarking."""

    name = "technology_radar"
    description = (
        "Gathers external research intelligence (arXiv, GitHub, HuggingFace), "
        "manages the Technology Radar, and evaluates candidate models and frameworks."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(
        self,
        radar: Optional[TechnologyRadar] = None,
        aggregator: Optional[ResearchCrawlerAggregator] = None,
        benchmark_pipeline: Optional[CandidateBenchmarkPipeline] = None,
    ):
        self.radar = radar or TechnologyRadar()
        self.aggregator = aggregator or ResearchCrawlerAggregator()
        self.benchmark_pipeline = benchmark_pipeline or CandidateBenchmarkPipeline(radar=self.radar)

    def execute(
        self,
        action: str,
        query: Optional[str] = None,
        quadrant: Optional[str] = None,
        ring: Optional[str] = None,
        item_id: Optional[str] = None,
        new_ring: Optional[str] = None,
        reason: Optional[str] = None,
        candidate_name: Optional[str] = None,
        candidate_type: Optional[str] = None,
        accuracy_score: Optional[float] = None,
        latency_ms: Optional[float] = None,
        safety_compliance: Optional[float] = None,
        limit: int = 5,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes Technology Radar operations."""
        act = action.upper()

        try:
            if act == "CRAWL":
                artifacts = self.aggregator.run_all(query=query, limit_per_source=limit)
                return ToolResult(
                    success=True,
                    output={
                        "total_artifacts": len(artifacts),
                        "artifacts": [a.to_dict() for a in artifacts],
                    },
                )

            elif act == "INGEST_CRAWL_TO_RADAR":
                artifacts = self.aggregator.run_all(query=query, limit_per_source=limit)
                items = self.aggregator.ingest_to_radar(self.radar, artifacts)
                return ToolResult(
                    success=True,
                    output={
                        "ingested_count": len(items),
                        "items": [it.to_dict() for it in items],
                    },
                )

            elif act == "QUERY_RADAR":
                if query:
                    items = self.radar.search(query)
                elif quadrant:
                    q = RadarQuadrant[quadrant.upper()]
                    items = self.radar.get_items_by_quadrant(q)
                elif ring:
                    r = RadarRing[ring.upper()]
                    items = self.radar.get_items_by_ring(r)
                else:
                    items = list(self.radar._items.values())

                return ToolResult(
                    success=True,
                    output={
                        "count": len(items),
                        "items": [it.to_dict() for it in items],
                    },
                )

            elif act == "UPDATE_RING":
                if not item_id or not new_ring:
                    return ToolResult(
                        success=False, output=None,
                        error="UPDATE_RING requires 'item_id' and 'new_ring'.",
                    )
                target_ring = RadarRing[new_ring.upper()]
                updated_item = self.radar.update_ring(
                    item_id=item_id,
                    new_ring=target_ring,
                    reason=reason or "Manual administrative ring transition",
                )
                if not updated_item:
                    return ToolResult(
                        success=False, output=None,
                        error=f"Item with ID '{item_id}' not found on Technology Radar.",
                    )
                return ToolResult(success=True, output=updated_item.to_dict())

            elif act == "BENCHMARK_CANDIDATE":
                if not candidate_name or not candidate_type:
                    return ToolResult(
                        success=False, output=None,
                        error="BENCHMARK_CANDIDATE requires 'candidate_name' and 'candidate_type'.",
                    )
                report = self.benchmark_pipeline.run_benchmark(
                    candidate_name=candidate_name,
                    candidate_type=candidate_type,
                    accuracy_score=accuracy_score if accuracy_score is not None else 0.85,
                    latency_ms=latency_ms if latency_ms is not None else 120.0,
                    safety_compliance=safety_compliance if safety_compliance is not None else 0.98,
                    item_id=item_id,
                )
                return ToolResult(success=True, output=report.to_dict())

            elif act == "RADAR_SUMMARY":
                summary = self.radar.get_radar_summary()
                return ToolResult(success=True, output=summary)

            else:
                return ToolResult(
                    success=False, output=None,
                    error=f"Unsupported technology radar action '{action}'.",
                )

        except Exception as exc:
            return ToolResult(success=False, output=None, error=f"Error executing '{action}': {str(exc)}")
