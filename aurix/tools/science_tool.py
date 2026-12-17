"""Universal Tool Gateway adapter for Scientific Discovery Engine.

Provides governed end-to-end research workflows: literature synthesis,
falsifiable hypothesis generation, RCT experiment protocol design,
statistical simulation execution, and multi-agent peer review.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.science.literature_synthesizer import LiteratureSynthesizer, ScientificPaper
from aurix.science.hypothesis_engine import HypothesisEngine, ScientificHypothesis
from aurix.science.experiment_designer import ExperimentDesigner, ExperimentProtocol
from aurix.science.simulation_runner import ScientificSimulationRunner, ExperimentOutcome
from aurix.science.peer_review import PeerReviewCommittee, PeerReviewReport


class ScienceDiscoveryTool(BaseTool):
    """Tool adapter for autonomous scientific literature synthesis, experiments, and peer review."""

    name = "scientific_discovery"
    description = (
        "Automates scientific research workflows: literature review, hypothesis synthesis with "
        "falsifiability gates, randomized controlled trial design, simulation execution with p-values, "
        "and multi-perspective peer review validation."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(
        self,
        literature: Optional[LiteratureSynthesizer] = None,
        hypotheses: Optional[HypothesisEngine] = None,
        designer: Optional[ExperimentDesigner] = None,
        simulator: Optional[ScientificSimulationRunner] = None,
        peer_review: Optional[PeerReviewCommittee] = None,
    ):
        self.literature = literature or LiteratureSynthesizer()
        self.hypotheses = hypotheses or HypothesisEngine()
        self.designer = designer or ExperimentDesigner()
        self.simulator = simulator or ScientificSimulationRunner()
        self.peer_review = peer_review or PeerReviewCommittee()

        self._latest_hypothesis: Optional[ScientificHypothesis] = None
        self._latest_protocol: Optional[ExperimentProtocol] = None
        self._latest_outcome: Optional[ExperimentOutcome] = None

    def execute(
        self,
        action: str,
        title: Optional[str] = None,
        authors: Optional[List[str]] = None,
        abstract: Optional[str] = None,
        claims: Optional[List[str]] = None,
        statement: Optional[str] = None,
        rationale: Optional[str] = None,
        independent_vars: Optional[List[str]] = None,
        dependent_vars: Optional[List[str]] = None,
        falsification_criteria: Optional[str] = None,
        hypothesis_id: Optional[str] = None,
        protocol_id: Optional[str] = None,
        effect_size: float = 0.5,
        alpha: float = 0.05,
        power: float = 0.80,
        simulate_refutation: bool = False,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes a scientific discovery operation."""
        action_upper = action.strip().upper()

        if action_upper == "INGEST_LITERATURE":
            paper_title = title or "Scalable Gossip Consensus in Heterogeneous P2P Meshes"
            paper_authors = authors or ["A. Turing", "C. Shannon"]
            paper_abstract = abstract or "Evaluates latency under packet jitter across 15 distributed nodes."
            paper_claims = claims or [
                "Gossip propagation scales logarithmically with network diameter.",
                "Unbatched messaging suffers severe head-of-line blocking under burst traffic.",
            ]

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "INGEST_LITERATURE", "title": paper_title},
                    dry_run=True,
                )

            paper = self.literature.ingest_paper(
                title=paper_title,
                authors=paper_authors,
                abstract=paper_abstract,
                claims=paper_claims,
            )
            gaps = self.literature.extract_knowledge_gaps()
            return ToolResult(
                success=True,
                output={
                    "paper": paper.to_dict(),
                    "discovered_gaps": [
                        {
                            "gap_id": g.gap_id,
                            "domain": g.domain,
                            "description": g.description,
                            "novelty": g.novelty_potential,
                        }
                        for g in gaps
                    ],
                },
            )

        elif action_upper == "SYNTHESIZE_HYPOTHESIS":
            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "SYNTHESIZE_HYPOTHESIS"},
                    dry_run=True,
                )

            # Use gaps if available
            gaps = self.literature._gaps
            primary_gap = gaps[0] if gaps else None

            hyp = self.hypotheses.formulate_hypothesis(
                gap=primary_gap,
                statement=statement,
                rationale=rationale,
                independent_vars=independent_vars,
                dependent_vars=dependent_vars,
                falsification_criteria=falsification_criteria,
            )
            is_falsifiable, f_msg = self.hypotheses.validate_falsifiability(hyp)
            self._latest_hypothesis = hyp

            return ToolResult(
                success=is_falsifiable,
                output={
                    "hypothesis": hyp.to_dict(),
                    "is_falsifiable": is_falsifiable,
                    "validation_notes": f_msg,
                },
                error=None if is_falsifiable else f_msg,
            )

        elif action_upper == "DESIGN_EXPERIMENT":
            hyp = self.hypotheses.get_hypothesis(hypothesis_id) if hypothesis_id else self._latest_hypothesis
            if not hyp:
                return ToolResult(success=False, output=None, error="No hypothesis provided or formulated.")

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "DESIGN_EXPERIMENT", "hypothesis_id": hyp.hypothesis_id},
                    dry_run=True,
                )

            protocol = self.designer.design_protocol(
                hypothesis=hyp,
                effect_size=effect_size,
                alpha=alpha,
                power=power,
            )
            self._latest_protocol = protocol
            return ToolResult(
                success=True,
                output={"protocol": protocol.to_dict()},
            )

        elif action_upper == "RUN_SIMULATION":
            prot = self.designer.get_protocol(protocol_id) if protocol_id else self._latest_protocol
            hyp = self.hypotheses.get_hypothesis(prot.hypothesis_id) if prot else self._latest_hypothesis
            if not prot or not hyp:
                return ToolResult(success=False, output=None, error="Protocol or hypothesis not specified.")

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "RUN_SIMULATION", "protocol_id": prot.protocol_id},
                    dry_run=True,
                )

            outcome = self.simulator.run_experiment(
                protocol=prot,
                hypothesis=hyp,
                simulate_refutation=simulate_refutation,
            )
            self._latest_outcome = outcome
            return ToolResult(
                success=True,
                output={"outcome": outcome.to_dict()},
            )

        elif action_upper == "PEER_REVIEW":
            prot = self._latest_protocol
            outc = self._latest_outcome
            if not prot or not outc:
                return ToolResult(success=False, output=None, error="Protocol and outcome are required for peer review.")

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "PEER_REVIEW", "outcome_id": outc.outcome_id},
                    dry_run=True,
                )

            report = self.peer_review.review_experiment(protocol=prot, outcome=outc)
            return ToolResult(
                success=True,
                output={"peer_review_report": report.to_dict()},
            )

        elif action_upper == "DISCOVERY_PIPELINE":
            # End-to-end automated pipeline
            # 1. Ingest Literature
            paper = self.literature.ingest_paper(
                title=title or "Empirical Scalability Limits of Decentralized Consensus",
                authors=authors or ["N. Wiener", "J. von Neumann"],
                abstract="Investigates consensus propagation latencies in distributed systems.",
                claims=["P2P sync degrades proportionally to square of cluster diameter."],
            )
            gaps = self.literature.extract_knowledge_gaps()

            # 2. Synthesize Hypothesis
            hyp = self.hypotheses.formulate_hypothesis(gap=gaps[0] if gaps else None)
            self._latest_hypothesis = hyp

            # 3. Design Experiment
            protocol = self.designer.design_protocol(hypothesis=hyp, effect_size=effect_size, alpha=alpha, power=power)
            self._latest_protocol = protocol

            # 4. Run Simulation
            outcome = self.simulator.run_experiment(protocol=protocol, hypothesis=hyp, simulate_refutation=simulate_refutation)
            self._latest_outcome = outcome

            # 5. Peer Review
            review = self.peer_review.review_experiment(protocol=protocol, outcome=outcome)

            return ToolResult(
                success=True,
                output={
                    "pipeline_status": "COMPLETED",
                    "paper_title": paper.title,
                    "hypothesis": hyp.to_dict(),
                    "protocol": protocol.to_dict(),
                    "outcome": outcome.to_dict(),
                    "peer_review": review.to_dict(),
                },
            )

        else:
            return ToolResult(
                success=False,
                output=None,
                error=(
                    f"Unknown action '{action}'. Supported actions: "
                    f"INGEST_LITERATURE, SYNTHESIZE_HYPOTHESIS, DESIGN_EXPERIMENT, "
                    f"RUN_SIMULATION, PEER_REVIEW, DISCOVERY_PIPELINE."
                ),
            )
