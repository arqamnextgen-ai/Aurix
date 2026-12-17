"""AURIX Milestone 22: Counterfactual Simulation & Future Scenarios.

Provides branching system state exploration, what-if architectural decision modeling,
Pareto branch trade-off evaluation, future stress testing, automated contingency plans,
and code refactoring impact evaluation.
"""

from aurix.counterfactual.branching_engine import (
    BranchComparisonResult,
    BranchMetrics,
    BranchingStateEngine,
    DecisionHypothesis,
    DecisionType,
    SimulationBranch,
)
from aurix.counterfactual.future_scenarios import (
    ContingencyAction,
    ContingencyPlan,
    FutureRiskCategory,
    FutureScenario,
    FutureScenarioEngine,
    HorizonPeriod,
)
from aurix.counterfactual.code_impact import (
    CodeImpactAssessment,
    CodeImpactEvaluator,
    CodeRefactorProposal,
    RefactorType,
)

__all__ = [
    "BranchComparisonResult",
    "BranchMetrics",
    "BranchingStateEngine",
    "DecisionHypothesis",
    "DecisionType",
    "SimulationBranch",
    "ContingencyAction",
    "ContingencyPlan",
    "FutureRiskCategory",
    "FutureScenario",
    "FutureScenarioEngine",
    "HorizonPeriod",
    "CodeImpactAssessment",
    "CodeImpactEvaluator",
    "CodeRefactorProposal",
    "RefactorType",
]
