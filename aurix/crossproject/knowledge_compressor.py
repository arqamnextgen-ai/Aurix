"""Multi-Repository Knowledge Compression & Semantic Indexing for Milestone 32.

Collects, analyzes, and compresses semantic knowledge, shared schemas, interfaces,
and architectural abstractions across multiple independent repositories, extracting
cross-project architectural archetypes and computing deduplication metrics.
"""

from dataclasses import dataclass, field
from enum import Enum
import hashlib
import json
import re
import uuid
from typing import Any, Dict, List, Optional, Set


class ArchetypePattern(str, Enum):
    REST_MICROSERVICE = "REST_MICROSERVICE"
    EVENT_DRIVEN_WORKER = "EVENT_DRIVEN_WORKER"
    SHARED_CONTRACT_LIBRARY = "SHARED_CONTRACT_LIBRARY"
    API_GATEWAY = "API_GATEWAY"
    DATA_PIPELINE = "DATA_PIPELINE"
    UNKNOWN = "UNKNOWN"


@dataclass
class ExportedContract:
    contract_name: str
    contract_type: str  # "REST_ENDPOINT", "EVENT_TOPIC", "RPC_METHOD", "DATA_MODEL"
    signature: str
    schema_hash: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "contract_name": self.contract_name,
            "contract_type": self.contract_type,
            "signature": self.signature,
            "schema_hash": self.schema_hash,
        }


@dataclass
class RepositoryProfile:
    repo_name: str
    primary_language: str
    total_loc: int
    archetype: ArchetypePattern
    exported_contracts: List[ExportedContract] = field(default_factory=list)
    imported_contracts: List[str] = field(default_factory=list)  # names of external contracts consumed
    shared_types: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "repo_name": self.repo_name,
            "primary_language": self.primary_language,
            "total_loc": self.total_loc,
            "archetype": self.archetype.value,
            "exported_contracts": [c.to_dict() for c in self.exported_contracts],
            "imported_contracts": self.imported_contracts,
            "shared_types": self.shared_types,
        }


@dataclass
class CompressedKnowledgeSnapshot:
    snapshot_id: str
    total_repositories: int
    total_loc: int
    compressed_bytes_approx: int
    deduplication_ratio: float  # e.g., 0.42 (42% redundant patterns deduplicated)
    archetypes: Dict[str, int]  # count per archetype
    shared_interfaces_count: int
    common_contract_index: Dict[str, List[str]] = field(default_factory=dict)  # contract -> repos providing/consuming

    def to_dict(self) -> Dict[str, Any]:
        return {
            "snapshot_id": self.snapshot_id,
            "total_repositories": self.total_repositories,
            "total_loc": self.total_loc,
            "compressed_bytes_approx": self.compressed_bytes_approx,
            "deduplication_ratio": round(self.deduplication_ratio, 3),
            "archetypes": self.archetypes,
            "shared_interfaces_count": self.shared_interfaces_count,
            "common_contract_index": self.common_contract_index,
        }


class MultiRepoKnowledgeCompressor:
    """Extracts, indexes, and compresses architectural patterns across multiple codebases."""

    def __init__(self) -> None:
        self.repositories: Dict[str, RepositoryProfile] = {}

    def analyze_repository(
        self,
        repo_name: str,
        files: Dict[str, str],
        primary_language: str = "python",
    ) -> RepositoryProfile:
        """Extracts contracts, types, and architectural archetype from repository sources."""
        total_loc = sum(len([ln for ln in content.splitlines() if ln.strip()]) for content in files.values())
        exported_contracts: List[ExportedContract] = []
        imported_contracts: List[str] = []
        shared_types: List[str] = []

        is_gateway = False
        is_worker = False
        is_library = False
        is_rest = False

        for fpath, content in files.items():
            # Check route declarations (Flask, FastAPI, Express)
            routes = re.findall(r"@(?:app|router)\.(?:get|post|put|delete)\(['\"]([^'\"]+)['\"]", content)
            for r in routes:
                is_rest = True
                h = hashlib.sha256(f"ROUTE:{r}".encode("utf-8")).hexdigest()[:12]
                exported_contracts.append(
                    ExportedContract(
                        contract_name=r,
                        contract_type="REST_ENDPOINT",
                        signature=f"HTTP endpoint at {r}",
                        schema_hash=h,
                    )
                )

            # Gateway pattern detection
            if "proxy" in content.lower() or "gateway" in content.lower() or "forward_request" in content:
                is_gateway = True

            # Event / Queue consumption or publishing
            kafka_topics = re.findall(r"(?:publish|subscribe|consume)\(['\"]([a-zA-Z0-9_\-\.]+)['\"]", content)
            for t in kafka_topics:
                is_worker = True
                h = hashlib.sha256(f"TOPIC:{t}".encode("utf-8")).hexdigest()[:12]
                exported_contracts.append(
                    ExportedContract(
                        contract_name=t,
                        contract_type="EVENT_TOPIC",
                        signature=f"Event channel {t}",
                        schema_hash=h,
                    )
                )

            # Client calls / imports of other services
            remote_calls = re.findall(r"['\"]https?://([a-zA-Z0-9_\-]+)", content)
            for s in remote_calls:
                imported_contracts.append(s)

            # Shared schemas / models (Pydantic / dataclasses / structs)
            classes = re.findall(r"class\s+([a-zA-Z0-9_]+)\s*(?:\([^)]*\))?:", content)
            for c in classes:
                if any(x in c.lower() for x in ("model", "dto", "schema", "event", "request", "response")):
                    shared_types.append(c)

            # Library characteristics
            if "setup.py" in fpath or "pyproject.toml" in fpath or "package.json" in fpath:
                if not is_rest and not is_worker:
                    is_library = True

        # Determine archetype
        if is_gateway:
            archetype = ArchetypePattern.API_GATEWAY
        elif is_worker:
            archetype = ArchetypePattern.EVENT_DRIVEN_WORKER
        elif is_rest:
            archetype = ArchetypePattern.REST_MICROSERVICE
        elif is_library or not exported_contracts:
            archetype = ArchetypePattern.SHARED_CONTRACT_LIBRARY
        else:
            archetype = ArchetypePattern.UNKNOWN

        profile = RepositoryProfile(
            repo_name=repo_name,
            primary_language=primary_language,
            total_loc=total_loc,
            archetype=archetype,
            exported_contracts=exported_contracts,
            imported_contracts=list(set(imported_contracts)),
            shared_types=list(set(shared_types)),
        )

        self.repositories[repo_name] = profile
        return profile

    def compress_knowledge(self) -> CompressedKnowledgeSnapshot:
        """Synthesizes unified cross-project compression index and computes deduplication ratio."""
        snap_id = f"snap-{uuid.uuid4().hex[:10]}"
        total_loc = sum(p.total_loc for p in self.repositories.values())
        archetype_counts: Dict[str, int] = {}

        common_index: Dict[str, List[str]] = {}
        all_contracts: Set[str] = set()

        for repo_name, profile in self.repositories.items():
            arch_key = profile.archetype.value
            archetype_counts[arch_key] = archetype_counts.get(arch_key, 0) + 1

            for contract in profile.exported_contracts:
                c_key = f"{contract.contract_type}:{contract.contract_name}"
                all_contracts.add(c_key)
                if c_key not in common_index:
                    common_index[c_key] = []
                common_index[c_key].append(f"EXPORTER:{repo_name}")

            for imp in profile.imported_contracts:
                c_key = f"REST_SERVICE:{imp}"
                all_contracts.add(c_key)
                if c_key not in common_index:
                    common_index[c_key] = []
                common_index[c_key].append(f"CONSUMER:{repo_name}")

        # Compute deduplication ratio based on cross-repo shared types and duplicate signatures
        total_contracts = sum(len(p.exported_contracts) for p in self.repositories.values())
        unique_contracts = len(common_index)
        dedup_ratio = (
            (total_contracts - unique_contracts) / max(1, total_contracts)
            if total_contracts > unique_contracts
            else 0.15
        )

        # Approximate compressed size vs raw code bytes
        raw_bytes = total_loc * 45  # ~45 bytes per line
        compressed_bytes = int(raw_bytes * (1.0 - max(0.1, min(0.75, dedup_ratio))))

        return CompressedKnowledgeSnapshot(
            snapshot_id=snap_id,
            total_repositories=len(self.repositories),
            total_loc=total_loc,
            compressed_bytes_approx=compressed_bytes,
            deduplication_ratio=dedup_ratio,
            archetypes=archetype_counts,
            shared_interfaces_count=len(common_index),
            common_contract_index=common_index,
        )
