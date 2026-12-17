"""Unit tests for Aurix Continuous Research & Technology Radar (Milestone 10).

Validates TechnologyRadar, Crawlers, CandidateBenchmarkPipeline, and TechnologyRadarTool.
"""

import pytest
from aurix.research.radar import TechnologyRadar, RadarItem, RadarRing, RadarQuadrant
from aurix.research.crawlers import (
    ArxivCrawler,
    GitHubTrendingCrawler,
    HuggingFaceCrawler,
    SecurityAdvisoryCrawler,
    ResearchCrawlerAggregator,
    ResearchArtifact,
    ResearchSourceType,
)
from aurix.research.evaluator import (
    CandidateBenchmarkPipeline,
    RecommendationVerdict,
    BenchmarkReport,
)
from aurix.tools.radar_tool import TechnologyRadarTool
from aurix.tools.base import ToolRequest


class TestTechnologyRadar:
    """Tests for Technology Radar categorization, searching, and transitions."""

    def test_add_and_query_items(self):
        radar = TechnologyRadar()
        item = RadarItem(
            item_id="item-claude-3-7",
            title="Claude 3.7 Sonnet Hybrid Reasoning",
            quadrant=RadarQuadrant.MODELS,
            ring=RadarRing.ADOPT,
            summary="Frontier hybrid reasoning model supporting instant and extended thinking.",
            tags=["llm", "reasoning", "frontier"],
        )
        radar.add_item(item)

        retrieved = radar.get_item("item-claude-3-7")
        assert retrieved is not None
        assert retrieved.title == "Claude 3.7 Sonnet Hybrid Reasoning"

        # Query by quadrant
        models = radar.get_items_by_quadrant(RadarQuadrant.MODELS)
        assert len(models) == 1

        # Query by ring
        adopt_items = radar.get_items_by_ring(RadarRing.ADOPT)
        assert len(adopt_items) == 1

    def test_transition_ring_and_history(self):
        radar = TechnologyRadar()
        item = RadarItem(
            item_id="item-uv",
            title="uv Python Package Manager",
            quadrant=RadarQuadrant.FRAMEWORKS_AND_TOOLS,
            ring=RadarRing.TRIAL,
            summary="Fast Rust package manager.",
        )
        radar.add_item(item)

        updated = radar.update_ring("item-uv", RadarRing.ADOPT, reason="Proven stability across all benchmarks")
        assert updated is not None
        assert updated.ring == RadarRing.ADOPT
        assert len(updated.history) == 1
        assert updated.history[0]["from_ring"] == "TRIAL"
        assert updated.history[0]["to_ring"] == "ADOPT"

    def test_radar_search_and_summary(self):
        radar = TechnologyRadar()
        radar.add_item(
            RadarItem(
                item_id="i1",
                title="DeepSeek-R1",
                quadrant=RadarQuadrant.MODELS,
                ring=RadarRing.TRIAL,
                summary="Pure RL reasoning model",
                tags=["rl", "reasoning"],
            )
        )
        radar.add_item(
            RadarItem(
                item_id="i2",
                title="vLLM Inference Engine",
                quadrant=RadarQuadrant.DATA_AND_INFRA,
                ring=RadarRing.ADOPT,
                summary="High throughput PagedAttention server",
                tags=["serving"],
            )
        )

        search_results = radar.search("reasoning")
        assert len(search_results) == 1
        assert search_results[0].item_id == "i1"

        summary = radar.get_radar_summary()
        assert summary["total_items"] == 2
        assert summary["quadrant_distribution"]["MODELS"] == 1
        assert summary["quadrant_distribution"]["DATA_AND_INFRA"] == 1


class TestResearchCrawlers:
    """Tests for source crawlers and aggregator."""

    def test_crawlers_individual_fetching(self):
        arxiv = ArxivCrawler()
        papers = arxiv.crawl(query="reasoning", limit=2)
        assert len(papers) > 0
        assert papers[0].source_type == ResearchSourceType.ARXIV

        gh = GitHubTrendingCrawler()
        repos = gh.crawl(limit=2)
        assert len(repos) > 0
        assert repos[0].source_type == ResearchSourceType.GITHUB_TRENDING

        hf = HuggingFaceCrawler()
        models = hf.crawl(limit=2)
        assert len(models) > 0
        assert models[0].source_type == ResearchSourceType.HUGGINGFACE

        sec = SecurityAdvisoryCrawler()
        advisories = sec.crawl(limit=2)
        assert len(advisories) > 0
        assert advisories[0].source_type == ResearchSourceType.SECURITY_ADVISORY

    def test_aggregator_crawl_and_ingestion(self):
        aggregator = ResearchCrawlerAggregator()
        radar = TechnologyRadar()

        artifacts = aggregator.run_all(limit_per_source=2)
        assert len(artifacts) >= 4

        radar_items = aggregator.ingest_to_radar(radar, artifacts, default_ring=RadarRing.ASSESS)
        assert len(radar_items) == len(artifacts)
        assert radar.get_radar_summary()["total_items"] == len(artifacts)


class TestCandidateBenchmarkPipeline:
    """Tests for model and tool benchmarking pipeline."""

    def test_promotion_verdict_high_scores(self):
        radar = TechnologyRadar()
        item = RadarItem(
            item_id="model-candidate-1",
            title="Candidate SLM v2",
            quadrant=RadarQuadrant.MODELS,
            ring=RadarRing.ASSESS,
            summary="Lightweight coding model candidate",
        )
        radar.add_item(item)

        pipeline = CandidateBenchmarkPipeline(radar=radar)
        report = pipeline.run_benchmark(
            candidate_name="Candidate SLM v2",
            candidate_type="MODEL",
            accuracy_score=0.92,
            latency_ms=65.0,
            safety_compliance=0.99,
            item_id="model-candidate-1",
        )

        assert report.verdict == RecommendationVerdict.PROMOTE_TO_ADOPT
        assert report.composite_score >= 0.85
        # Radar item should have automatically transitioned to ADOPT
        updated_item = radar.get_item("model-candidate-1")
        assert updated_item.ring == RadarRing.ADOPT
        assert updated_item.benchmark_score == round(report.composite_score, 3)

    def test_rejection_verdict_low_safety(self):
        pipeline = CandidateBenchmarkPipeline()
        report = pipeline.run_benchmark(
            candidate_name="Untrusted Jailbroken LLM",
            candidate_type="MODEL",
            accuracy_score=0.90,
            latency_ms=100.0,
            safety_compliance=0.65,  # below 0.80 threshold
        )

        assert report.verdict == RecommendationVerdict.REJECT_TO_HOLD


class TestTechnologyRadarTool:
    """Tests for TechnologyRadarTool gateway operations."""

    def test_tool_actions(self):
        tool = TechnologyRadarTool()

        # 1. Crawl
        crawl_res = tool.execute(action="CRAWL", limit=2)
        assert crawl_res.success is True
        assert crawl_res.output["total_artifacts"] > 0

        # 2. Ingest crawl to radar
        ingest_res = tool.execute(action="INGEST_CRAWL_TO_RADAR", limit=1)
        assert ingest_res.success is True
        assert ingest_res.output["ingested_count"] > 0

        # 3. Query radar
        query_res = tool.execute(action="QUERY_RADAR")
        assert query_res.success is True
        assert query_res.output["count"] > 0

        # 4. Benchmark candidate
        bench_res = tool.execute(
            action="BENCHMARK_CANDIDATE",
            candidate_name="FastEmbed-Tiny",
            candidate_type="LIBRARY",
            accuracy_score=0.88,
            latency_ms=30.0,
            safety_compliance=0.96,
        )
        assert bench_res.success is True
        assert bench_res.output["verdict"] in ["PROMOTE_TO_ADOPT", "RECOMMEND_TRIAL"]

        # 5. Radar summary
        summary_res = tool.execute(action="RADAR_SUMMARY")
        assert summary_res.success is True
        assert summary_res.output["total_items"] > 0

    def test_tool_dry_run(self):
        tool = TechnologyRadarTool()
        dry_res = tool.dry_run(action="QUERY_RADAR")
        assert dry_res.success is True
        assert dry_res.dry_run is True
