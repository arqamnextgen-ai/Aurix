"""Universal Tool Gateway adapter for Knowledge Provenance & Reality Verification Subsystem.

Provides governed access to Merkle-DAG lineage tracking, independent reality verification
against ground truth, and multi-agent competitive benchmarking.
"""

from typing import Any, Dict, List, Optional
import uuid

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.provenance.provenance_graph import (
    KnowledgeProvenanceGraph,
    ProvenanceEdgeType,
    ProvenanceNodeType,
)
from aurix.provenance.reality_verifier import (
    FactualClaim,
    RealityVerifier,
)
from aurix.provenance.competition_arena import (
    AgentCompetitionArena,
    CandidateSolution,
)


class KnowledgeProvenanceTool(BaseTool):
    """Tool adapter for cryptographic provenance tracking and reality verification."""

    name = "knowledge_provenance"
    description = (
        "Tracks cryptographic data provenance and Merkle lineage across model inferences, "
        "verifies factual claims against ground-truth reality, and benchmarks competing agent outputs."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(
        self,
        provenance_graph: Optional[KnowledgeProvenanceGraph] = None,
        reality_verifier: Optional[RealityVerifier] = None,
        arena: Optional[AgentCompetitionArena] = None,
    ):
        self.provenance_graph = provenance_graph or KnowledgeProvenanceGraph()
        self.reality_verifier = reality_verifier or RealityVerifier()
        self.arena = arena or AgentCompetitionArena(
            provenance_graph=self.provenance_graph,
            reality_verifier=self.reality_verifier,
        )

    def execute(
        self,
        action: str,
        node_type: Optional[str] = None,
        content_payload: Optional[str] = None,
        parent_hashes: Optional[List[str]] = None,
        creator_id: str = "aurix-kernel",
        node_id: Optional[str] = None,
        source_id: Optional[str] = None,
        target_id: Optional[str] = None,
        edge_type: Optional[str] = None,
        target_node_id: Optional[str] = None,
        statement: Optional[str] = None,
        domain: str = "SYSTEM_METRIC",
        citations: Optional[List[str]] = None,
        statements: Optional[List[str]] = None,
        task_prompt: Optional[str] = None,
        candidate_solutions: Optional[List[Dict[str, Any]]] = None,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes governed provenance and verification actions."""
        act = (action or "").upper()
        is_dry = dry_run or kwargs.get("dry_run", False)

        if is_dry:
            return ToolResult(
                success=True,
                output={
                    "mode": "DRY_RUN",
                    "action": act,
                    "target": target_node_id or statement or task_prompt,
                    "simulated_outcome": "Governed action validated by Provenance Firewall without state mutation.",
                },
                dry_run=True,
                metadata={"dry_run": True},
            )

        try:
            if act == "RECORD_PROVENANCE_NODE":
                if not content_payload:
                    return ToolResult(success=False, output=None, error="Parameter 'content_payload' is required.")

                ntype = ProvenanceNodeType(node_type) if node_type else ProvenanceNodeType.MODEL_INFERENCE
                node = self.provenance_graph.add_node(
                    node_type=ntype,
                    content_payload=content_payload,
                    parent_hashes=parent_hashes,
                    creator_id=creator_id,
                    node_id=node_id,
                )
                return ToolResult(
                    success=True,
                    output={"provenance_node": node.to_dict()},
                    metadata={"content_hash": node.content_hash},
                )

            elif act == "LINK_PROVENANCE_EDGE":
                if not source_id or not target_id:
                    return ToolResult(success=False, output=None, error="Parameters 'source_id' and 'target_id' are required.")

                etype = ProvenanceEdgeType(edge_type) if edge_type else ProvenanceEdgeType.DERIVED_FROM
                edge = self.provenance_graph.link_edge(source_id=source_id, target_id=target_id, edge_type=etype)
                return ToolResult(
                    success=True,
                    output={"edge": edge.to_dict()},
                )

            elif act == "TRACE_LINEAGE":
                t_id = target_node_id or node_id
                if not t_id:
                    return ToolResult(success=False, output=None, error="Parameter 'target_node_id' is required.")

                trace = self.provenance_graph.trace_lineage(t_id)
                return ToolResult(
                    success=True,
                    output={"lineage_trace": trace.to_dict()},
                    metadata={"target_hash": trace.target_hash},
                )

            elif act == "VERIFY_CHAIN_INTEGRITY":
                audit = self.provenance_graph.verify_graph_integrity()
                return ToolResult(
                    success=True,
                    output=audit,
                )

            elif act == "VERIFY_FACTUAL_CLAIM":
                if not statement:
                    return ToolResult(success=False, output=None, error="Parameter 'statement' is required.")

                claim = FactualClaim(
                    claim_id=f"claim-{uuid.uuid4().hex[:6]}",
                    statement=statement,
                    domain=domain,
                    claimed_by=creator_id,
                    citations=citations or [],
                )
                verdict = self.reality_verifier.verify_claim(claim)
                return ToolResult(
                    success=True,
                    output={"verdict": verdict.to_dict()},
                    metadata={"verdict_status": verdict.status.value},
                )

            elif act == "VERIFY_BATCH_CLAIMS":
                st_list = statements or ([statement] if statement else [])
                claims = [
                    FactualClaim(
                        claim_id=f"claim-{idx}",
                        statement=s,
                        domain=domain,
                        claimed_by=creator_id,
                    )
                    for idx, s in enumerate(st_list)
                ]
                batch_res = self.reality_verifier.verify_batch(claims)
                return ToolResult(
                    success=True,
                    output=batch_res,
                )

            elif act == "RUN_COMPETITION_ARENA":
                if not task_prompt:
                    return ToolResult(success=False, output=None, error="Parameter 'task_prompt' is required.")

                candidates = []
                raw_cands = candidate_solutions or [
                    {"agent_name": "Agent-Alpha", "solution_code": "def solve(): return 42", "reasoning": "Direct approach"},
                    {"agent_name": "Agent-Beta", "solution_code": "def solve() -> int:\n    try:\n        return 42\n    except Exception:\n        return 0", "reasoning": "Defensive approach"},
                ]
                for idx, c in enumerate(raw_cands):
                    candidates.append(CandidateSolution(
                        candidate_id=f"cand-{idx}",
                        agent_name=c.get("agent_name", f"Agent-{idx}"),
                        solution_code=c.get("solution_code", ""),
                        reasoning_trace=c.get("reasoning", ""),
                        execution_time_ms=c.get("execution_time_ms", 100.0),
                    ))

                comp_res = self.arena.run_competition(task_prompt=task_prompt, candidates=candidates)
                return ToolResult(
                    success=True,
                    output={"competition_result": comp_res.to_dict()},
                    metadata={"winner_agent": comp_res.winner_agent_name},
                )

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported action: '{act}'. Valid actions: RECORD_PROVENANCE_NODE, LINK_PROVENANCE_EDGE, TRACE_LINEAGE, VERIFY_CHAIN_INTEGRITY, VERIFY_FACTUAL_CLAIM, VERIFY_BATCH_CLAIMS, RUN_COMPETITION_ARENA",
                )

        except Exception as ex:
            return ToolResult(success=False, output=None, error=str(ex))
