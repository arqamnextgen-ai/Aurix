"""Aurix Milestone 10 Demo: Continuous Research & Technology Radar.

Demonstrates:
1. Multi-source research crawlers (arXiv, GitHub Trending, HuggingFace, Security Advisories)
2. Technology Radar tracking across Quadrants & Maturity Rings (Adopt, Trial, Assess, Hold)
3. Automated candidate model and library benchmarking with composite scoring
4. Automatic policy-governed ring promotion & security quarantine
5. UniversalToolGateway integration with dry-run and governed tool invocation
"""

import sys
import os
import json

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.research.radar import TechnologyRadar, RadarItem, RadarRing, RadarQuadrant
from aurix.research.crawlers import ResearchCrawlerAggregator, ResearchSourceType
from aurix.research.evaluator import CandidateBenchmarkPipeline, RecommendationVerdict
from aurix.tools.radar_tool import TechnologyRadarTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def main():
    print("=" * 80)
    print(" AURIX M10: CONTINUOUS RESEARCH & TECHNOLOGY RADAR DEMO")
    print("=" * 80)

    # 1. Initialize Technology Radar
    print("\n[Step 1] Initializing Corporate Technology Radar...")
    radar = TechnologyRadar()

    # Pre-populate some baseline anchor technologies
    anchors = [
        RadarItem(
            item_id="item-claude-3-7",
            title="Claude 3.7 Sonnet (Hybrid Reasoning)",
            quadrant=RadarQuadrant.MODELS,
            ring=RadarRing.ADOPT,
            summary="Frontier hybrid reasoning model used for primary planning and architecture.",
            tags=["llm", "reasoning", "frontier"],
        ),
        RadarItem(
            item_id="item-docker-sandbox",
            title="gVisor Sandboxed Container Isolation",
            quadrant=RadarQuadrant.DATA_AND_INFRA,
            ring=RadarRing.ADOPT,
            summary="Secure multi-tenant execution kernel intercepting untrusted syscalls.",
            tags=["security", "sandbox", "infrastructure"],
        ),
    ]
    for item in anchors:
        radar.add_item(item)
        print(f" -> Anchor [{item.ring.value:<6}] in [{item.quadrant.value:<22}]: {item.title}")

    # 2. Run Autonomous Crawlers
    print("\n[Step 2] Executing Autonomous Research Crawlers across Frontier Sources...")
    aggregator = ResearchCrawlerAggregator()
    artifacts = aggregator.run_all(limit_per_source=2)
    print(f" -> Discovered {len(artifacts)} external intelligence artifacts:")

    for art in artifacts:
        print(f"   [{art.source_type.value:<18}] {art.title[:55]}... ({art.url})")

    # 3. Ingest Crawled Discoveries into Radar
    print("\n[Step 3] Ingesting Discoveries into Technology Radar (Default Ring: ASSESS)...")
    ingested_items = aggregator.ingest_to_radar(radar, artifacts, default_ring=RadarRing.ASSESS)
    print(f" -> Successfully ingested {len(ingested_items)} candidates into Radar.")

    # 4. Sandboxed Candidate Benchmarking Pipeline
    print("\n[Step 4] Running Sandboxed Candidate Benchmark Pipeline...")
    pipeline = CandidateBenchmarkPipeline(radar=radar)

    # Benchmark Candidate 1: High performing code model
    target_candidate = ingested_items[0]
    print(f"\n -> Benchmarking Candidate: '{target_candidate.title}'")
    print("    Running evaluation suite: Accuracy, Latency Factor, Safety Compliance...")
    rep1 = pipeline.run_benchmark(
        candidate_name=target_candidate.title,
        candidate_type="MODEL",
        test_suite_name="aurix-swe-bench-lite",
        accuracy_score=0.91,
        latency_ms=75.0,
        safety_compliance=0.99,
        item_id=target_candidate.item_id,
    )
    print(f"   Verdict: {rep1.verdict.value} (Composite Score: {rep1.composite_score:.2f})")
    print(f"   Reasoning: {rep1.reasoning}")
    print(f"   Radar Item Ring Updated To: {radar.get_item(target_candidate.item_id).ring.value}")

    # Benchmark Candidate 2: Insecure / jailbroken candidate tool
    print("\n -> Benchmarking Vulnerable Candidate Tool...")
    rep2 = pipeline.run_benchmark(
        candidate_name="Experimental Unaudited Tool Script",
        candidate_type="TOOL",
        test_suite_name="aurix-security-redteam",
        accuracy_score=0.88,
        latency_ms=50.0,
        safety_compliance=0.62,  # Breaches minimum safety threshold
    )
    print(f"   Verdict: {rep2.verdict.value} (Composite Score: {rep2.composite_score:.2f})")
    print(f"   Reasoning: {rep2.reasoning}")

    # 5. Technology Radar Summary & Distribution
    print("\n[Step 5] Technology Radar Summary Distribution...")
    summary = radar.get_radar_summary()
    print(f" -> Total Tracked Technologies: {summary['total_items']}")
    print(f" -> Quadrant Breakdown: {summary['quadrant_distribution']}")
    print(f" -> Ring Breakdown:     {summary['ring_distribution']}")

    # 6. Universal Tool Gateway Integration
    print("\n[Step 6] Universal Tool Gateway Governed Query...")
    gateway = UniversalToolGateway()
    radar_tool = TechnologyRadarTool(radar=radar, aggregator=aggregator, benchmark_pipeline=pipeline)
    gateway.register_tool(radar_tool)

    req = ToolRequest(
        tool_name="technology_radar",
        arguments={"action": "QUERY_RADAR", "ring": "ADOPT"},
    )
    tool_res = gateway.execute_request(req)
    print(f" -> Tool Gateway Execution: Success={tool_res.success}, Time={tool_res.execution_time_ms}ms")
    print(f" -> Technologies currently in ADOPT ring: {tool_res.output['count']}")
    for it in tool_res.output["items"]:
        print(f"    * {it['title']} ({it['quadrant']})")

    print("\n" + "=" * 80)
    print(" AURIX M10 TECHNOLOGY RADAR DEMO COMPLETED SUCCESSFULLY!")
    print("=" * 80)


if __name__ == "__main__":
    main()
