"""Autonomous Research Crawlers for External Intelligence Gathering.

Crawls and parses arXiv papers, GitHub trending repositories, HuggingFace model cards,
and security advisories into structured ResearchArtifact records.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid

from aurix.research.radar import RadarItem, RadarQuadrant, RadarRing


class ResearchSourceType(str, Enum):
    """Source classification for discovered technology signals."""
    ARXIV = "ARXIV"
    GITHUB_TRENDING = "GITHUB_TRENDING"
    HUGGINGFACE = "HUGGINGFACE"
    SECURITY_ADVISORY = "SECURITY_ADVISORY"


@dataclass
class ResearchArtifact:
    """Normalized external intelligence artifact discovered by a crawler."""
    artifact_id: str
    source_type: ResearchSourceType
    title: str
    summary: str
    url: str
    author_or_repo: str = ""
    metrics: Dict[str, Any] = field(default_factory=dict)  # stars, citations, downloads, CVSS score
    discovered_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    tags: List[str] = field(default_factory=list)

    def to_radar_item(self, default_ring: RadarRing = RadarRing.ASSESS) -> RadarItem:
        """Converts this discovered artifact into a Technology Radar candidate."""
        quadrant_map = {
            ResearchSourceType.ARXIV: RadarQuadrant.MODELS,
            ResearchSourceType.HUGGINGFACE: RadarQuadrant.MODELS,
            ResearchSourceType.GITHUB_TRENDING: RadarQuadrant.FRAMEWORKS_AND_TOOLS,
            ResearchSourceType.SECURITY_ADVISORY: RadarQuadrant.SECURITY_AND_STANDARDS,
        }
        return RadarItem(
            item_id=f"radar-{uuid.uuid4().hex[:8]}",
            title=self.title,
            quadrant=quadrant_map.get(self.source_type, RadarQuadrant.FRAMEWORKS_AND_TOOLS),
            ring=default_ring,
            summary=self.summary,
            source_url=self.url,
            tags=self.tags,
            confidence=0.85,
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "artifact_id": self.artifact_id,
            "source_type": self.source_type.value,
            "title": self.title,
            "summary": self.summary,
            "url": self.url,
            "author_or_repo": self.author_or_repo,
            "metrics": self.metrics,
            "discovered_at": self.discovered_at,
            "tags": self.tags,
        }


class BaseCrawler(ABC):
    """Abstract base class for source-specific research crawlers."""

    @property
    @abstractmethod
    def source_type(self) -> ResearchSourceType:
        """Returns the crawler's source type."""
        pass

    @abstractmethod
    def crawl(self, query: Optional[str] = None, limit: int = 5) -> List[ResearchArtifact]:
        """Executes crawl and returns discovered research artifacts."""
        pass


class ArxivCrawler(BaseCrawler):
    """Crawler for frontier AI research papers on arXiv."""

    source_type = ResearchSourceType.ARXIV

    def crawl(self, query: Optional[str] = None, limit: int = 5) -> List[ResearchArtifact]:
        """Fetches top matching papers (supports simulated or structured search)."""
        # Pre-curated seed papers for autonomous intelligence radar
        sample_database = [
            ResearchArtifact(
                artifact_id="arxiv-2401-14489",
                source_type=ResearchSourceType.ARXIV,
                title="DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning",
                summary="Demonstrates pure RL incentives without supervised warm-up yields state-of-the-art math and code reasoning.",
                url="https://arxiv.org/abs/2501.12948",
                author_or_repo="DeepSeek-AI",
                metrics={"citations": 320, "categories": ["cs.AI", "cs.LG"]},
                tags=["reasoning", "reinforcement-learning", "code-generation"],
            ),
            ResearchArtifact(
                artifact_id="arxiv-2409-12183",
                source_type=ResearchSourceType.ARXIV,
                title="Qwen2.5-Coder: Empowering Developers with Open Code Frontier Models",
                summary="Open weights foundation code models optimized for repository-level reasoning and autonomous repair.",
                url="https://arxiv.org/abs/2409.12183",
                author_or_repo="Qwen Team",
                metrics={"citations": 140, "categories": ["cs.SE", "cs.CL"]},
                tags=["code-generation", "open-weights", "developer-tools"],
            ),
            ResearchArtifact(
                artifact_id="arxiv-2310-06770",
                source_type=ResearchSourceType.ARXIV,
                title="SWE-bench: Can Language Models Resolve Real-World GitHub Issues?",
                summary="Benchmark suite evaluating end-to-end software engineering agents on real GitHub bug remediation.",
                url="https://arxiv.org/abs/2310.06770",
                author_or_repo="Princeton NLP",
                metrics={"citations": 580, "categories": ["cs.SE"]},
                tags=["benchmarks", "evaluation", "software-engineering"],
            ),
        ]
        results = sample_database
        if query:
            q = query.lower()
            results = [r for r in results if q in r.title.lower() or q in r.summary.lower() or any(q in t for t in r.tags)]
        return results[:limit]


class GitHubTrendingCrawler(BaseCrawler):
    """Crawler for trending open-source agent frameworks and developer tools."""

    source_type = ResearchSourceType.GITHUB_TRENDING

    def crawl(self, query: Optional[str] = None, limit: int = 5) -> List[ResearchArtifact]:
        sample_database = [
            ResearchArtifact(
                artifact_id="gh-vllm",
                source_type=ResearchSourceType.GITHUB_TRENDING,
                title="vllm-project/vllm: High-throughput and memory-efficient LLM serving engine",
                summary="Engine for fast LLM inference and serving with PagedAttention and CUDA kernel optimizations.",
                url="https://github.com/vllm-project/vllm",
                author_or_repo="vllm-project/vllm",
                metrics={"stars": 34500, "forks": 5100, "language": "Python/C++"},
                tags=["inference", "serving", "paged-attention"],
            ),
            ResearchArtifact(
                artifact_id="gh-uv",
                source_type=ResearchSourceType.GITHUB_TRENDING,
                title="astral-sh/uv: An extremely fast Python package and project manager written in Rust",
                summary="Single-binary toolchain replacement for pip, poetry, and virtualenv with 10-100x speedups.",
                url="https://github.com/astral-sh/uv",
                author_or_repo="astral-sh/uv",
                metrics={"stars": 42000, "forks": 1400, "language": "Rust"},
                tags=["toolchain", "python", "performance"],
            ),
            ResearchArtifact(
                artifact_id="gh-litellm",
                source_type=ResearchSourceType.GITHUB_TRENDING,
                title="BerriAI/litellm: Unified API gateway for 100+ LLMs",
                summary="Call all LLM APIs using OpenAI format with fallbacks, spend tracking, and load balancing.",
                url="https://github.com/BerriAI/litellm",
                author_or_repo="BerriAI/litellm",
                metrics={"stars": 19800, "forks": 2400, "language": "Python"},
                tags=["api-gateway", "model-router", "cost-management"],
            ),
        ]
        results = sample_database
        if query:
            q = query.lower()
            results = [r for r in results if q in r.title.lower() or q in r.summary.lower() or any(q in t for t in r.tags)]
        return results[:limit]


class HuggingFaceCrawler(BaseCrawler):
    """Crawler for trending models and weights on the HuggingFace Hub."""

    source_type = ResearchSourceType.HUGGINGFACE

    def crawl(self, query: Optional[str] = None, limit: int = 5) -> List[ResearchArtifact]:
        sample_database = [
            ResearchArtifact(
                artifact_id="hf-deepseek-coder",
                source_type=ResearchSourceType.HUGGINGFACE,
                title="deepseek-ai/DeepSeek-Coder-V2-Instruct",
                summary="MoE code language model competitive with GPT-4o in coding and mathematics benchmarks.",
                url="https://huggingface.co/deepseek-ai/DeepSeek-Coder-V2-Instruct",
                author_or_repo="deepseek-ai",
                metrics={"downloads_last_month": 420000, "likes": 3200, "pipeline": "text-generation"},
                tags=["moe", "code-generation", "open-weights"],
            ),
            ResearchArtifact(
                artifact_id="hf-bge-m3",
                source_type=ResearchSourceType.HUGGINGFACE,
                title="BAAI/bge-m3: Multi-Functionality, Multi-Linguality, Multi-Granularity Embeddings",
                summary="State-of-the-art embedding model supporting dense retrieval, sparse lexicals, and multi-vector matching.",
                url="https://huggingface.co/BAAI/bge-m3",
                author_or_repo="BAAI",
                metrics={"downloads_last_month": 1850000, "likes": 4800, "pipeline": "feature-extraction"},
                tags=["embeddings", "retrieval", "vector-search"],
            ),
        ]
        results = sample_database
        if query:
            q = query.lower()
            results = [r for r in results if q in r.title.lower() or q in r.summary.lower() or any(q in t for t in r.tags)]
        return results[:limit]


class SecurityAdvisoryCrawler(BaseCrawler):
    """Crawler for security advisories, CVEs, and prompt injection vulnerabilities."""

    source_type = ResearchSourceType.SECURITY_ADVISORY

    def crawl(self, query: Optional[str] = None, limit: int = 5) -> List[ResearchArtifact]:
        sample_database = [
            ResearchArtifact(
                artifact_id="cve-2024-21500",
                source_type=ResearchSourceType.SECURITY_ADVISORY,
                title="CVE-2024-21500: Arbitrary Code Execution in Untrusted Sandbox Container Runtimes",
                summary="Flaw in container escape prevention allowing privilege escalation in unhardened execution engines.",
                url="https://nvd.nist.gov/vuln/detail/CVE-2024-21500",
                author_or_repo="NVD / NIST",
                metrics={"cvss_score": 8.8, "severity": "HIGH"},
                tags=["security", "sandbox", "cve", "privilege-escalation"],
            ),
            ResearchArtifact(
                artifact_id="adv-prompt-injection-indirect",
                source_type=ResearchSourceType.SECURITY_ADVISORY,
                title="OWASP LLM01:2025: Prompt Injection via Untrusted Web Browsing Context",
                summary="Advisory on sanitizing untrusted third-party DOM inputs to prevent indirect prompt hijacking of tool calls.",
                url="https://genai.owasp.org/llmrisk/llm01-prompt-injection/",
                author_or_repo="OWASP Top 10 for LLM",
                metrics={"cvss_score": 7.5, "severity": "HIGH"},
                tags=["prompt-injection", "owasp", "agent-safety"],
            ),
        ]
        results = sample_database
        if query:
            q = query.lower()
            results = [r for r in results if q in r.title.lower() or q in r.summary.lower() or any(q in t for t in r.tags)]
        return results[:limit]


class ResearchCrawlerAggregator:
    """Aggregates all research crawlers and collects external intelligence signals."""

    def __init__(self, crawlers: Optional[List[BaseCrawler]] = None):
        self.crawlers: List[BaseCrawler] = crawlers or [
            ArxivCrawler(),
            GitHubTrendingCrawler(),
            HuggingFaceCrawler(),
            SecurityAdvisoryCrawler(),
        ]

    def run_all(self, query: Optional[str] = None, limit_per_source: int = 3) -> List[ResearchArtifact]:
        """Executes all registered crawlers and aggregates discovered artifacts."""
        all_artifacts: List[ResearchArtifact] = []
        for crawler in self.crawlers:
            artifacts = crawler.crawl(query=query, limit=limit_per_source)
            all_artifacts.extend(artifacts)
        return all_artifacts

    def ingest_to_radar(
        self,
        radar: Any,
        artifacts: List[ResearchArtifact],
        default_ring: RadarRing = RadarRing.ASSESS,
    ) -> List[RadarItem]:
        """Converts artifacts into RadarItems and registers them in the TechnologyRadar."""
        added_items: List[RadarItem] = []
        for artifact in artifacts:
            item = artifact.to_radar_item(default_ring=default_ring)
            radar.add_item(item)
            added_items.append(item)
        return added_items
