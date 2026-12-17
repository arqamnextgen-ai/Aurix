"""Universal Tool Gateway adapter for Autonomous Experiment Designer & Synthetic Environments.

Provides governed access to synthetic test environments, mock APIs & databases,
controlled experiment loops, statistical significance evaluation, and skill
capability evolution graphs.
"""

from typing import Any, Callable, Dict, List, Optional
import math
import random
import uuid

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.synthetic.environment_builder import (
    SyntheticEnvironmentBuilder,
    SyntheticEnvironment,
)
from aurix.synthetic.experiment_designer import (
    AutonomousExperimentDesigner,
    ExperimentTreatment,
    MetricObjective,
)
from aurix.synthetic.evolution_graph import (
    SkillEvolutionGraph,
    CapabilityDependency,
    DependencyType,
)


class AutonomousExperimentTool(BaseTool):
    """Tool adapter for autonomous experiment loops, synthetic environments, and skill evolution."""

    name = "autonomous_experiment"
    description = (
        "Provisions isolated synthetic environments with mock APIs and databases, "
        "designs and executes autonomous hypothesis experiment loops with statistical significance, "
        "and tracks skill capability evolution against dependency drift."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        env_builder: Optional[SyntheticEnvironmentBuilder] = None,
        designer: Optional[AutonomousExperimentDesigner] = None,
        evolution_graph: Optional[SkillEvolutionGraph] = None,
    ) -> None:
        self.builder = env_builder or SyntheticEnvironmentBuilder()
        self.designer = designer or AutonomousExperimentDesigner()
        self.evolution_graph = evolution_graph or SkillEvolutionGraph()

    def execute(
        self,
        action: Optional[str] = None,
        # Environment builder parameters
        env_id: Optional[str] = None,
        name: Optional[str] = None,
        path: Optional[str] = None,
        method: str = "GET",
        status_code: int = 200,
        response_payload: Optional[Any] = None,
        latency_ms: float = 5.0,
        failure_rate: float = 0.0,
        headers: Optional[Dict[str, str]] = None,
        payload: Optional[Any] = None,
        table_name: Optional[str] = None,
        schema: Optional[Dict[str, str]] = None,
        count: int = 20,
        include_edge_cases: bool = True,
        target_endpoint: Optional[str] = None,
        fault_type: str = "LATENCY_SPIKE",
        parameters: Optional[Dict[str, Any]] = None,
        # Experiment designer parameters
        hypothesis_id: Optional[str] = None,
        statement: Optional[str] = None,
        target_metric: str = "latency_ms",
        objective: str = "MINIMIZE_LATENCY",
        baseline_threshold: float = 100.0,
        expected_delta_percent: float = 20.0,
        treatments: Optional[List[Dict[str, Any]]] = None,
        sample_size: int = 20,
        experiment_id: Optional[str] = None,
        max_iterations: Optional[int] = None,
        # Skill evolution parameters
        skill_id: Optional[str] = None,
        skill_name: Optional[str] = None,
        version: str = "1.0.0",
        dependencies: Optional[List[Dict[str, Any]]] = None,
        parent_skill_id: Optional[str] = None,
        mutation_notes: str = "Automated mutation",
        dependency_id: Optional[str] = None,
        new_version: Optional[str] = None,
        new_signature_hash: str = "",
        new_parameters: Optional[Dict[str, Any]] = None,
        benchmark_score: float = 80.0,
        minimum_threshold: float = 75.0,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes synthetic environment, experiment design, or evolution operations."""
        raw_action = action or kwargs.get("action")
        if not raw_action:
            return ToolResult(
                success=False,
                output=None,
                error="AutonomousExperimentTool requires 'action'.",
            )
        act = raw_action.upper()

        try:
            # ------------------------------------------------------------------
            # Synthetic Environment Operations
            # ------------------------------------------------------------------
            if act == "PROVISION_SYNTHETIC_ENV":
                env_name = name or "sandbox_env"
                env = self.builder.provision_environment(name=env_name, env_id=env_id)
                return ToolResult(success=True, output=env.to_dict())

            elif act == "MOCK_API_ENDPOINT":
                if not env_id or not path:
                    return ToolResult(
                        success=False, output=None,
                        error="MOCK_API_ENDPOINT requires 'env_id' and 'path'.",
                    )
                env = self.builder.get_environment(env_id)
                if not env:
                    return ToolResult(success=False, output=None, error=f"Environment '{env_id}' not found.")
                ep = env.add_mock_endpoint(
                    path=path,
                    method=method,
                    status_code=status_code,
                    response_payload=response_payload,
                    latency_ms=latency_ms,
                    failure_rate=failure_rate,
                )
                return ToolResult(
                    success=True,
                    output={"endpoint_id": ep.endpoint_id, "path": ep.path, "method": ep.method, "status_code": ep.status_code},
                )

            elif act == "SIMULATE_REQUEST":
                if not env_id or not path:
                    return ToolResult(
                        success=False, output=None,
                        error="SIMULATE_REQUEST requires 'env_id' and 'path'.",
                    )
                env = self.builder.get_environment(env_id)
                if not env:
                    return ToolResult(success=False, output=None, error=f"Environment '{env_id}' not found.")
                res = env.simulate_request(path=path, method=method, headers=headers, payload=payload)
                return ToolResult(success=res["success"], output=res)

            elif act == "SEED_SYNTHETIC_DATA":
                if not env_id or not table_name or not schema:
                    return ToolResult(
                        success=False, output=None,
                        error="SEED_SYNTHETIC_DATA requires 'env_id', 'table_name', and 'schema'.",
                    )
                env = self.builder.get_environment(env_id)
                if not env:
                    return ToolResult(success=False, output=None, error=f"Environment '{env_id}' not found.")
                inserted = env.seed_table(
                    table_name=table_name,
                    schema=schema,
                    count=count,
                    include_edge_cases=include_edge_cases,
                )
                return ToolResult(
                    success=True,
                    output={"table_name": table_name, "rows_inserted": inserted},
                )

            elif act == "INJECT_FAULT":
                if not env_id or not target_endpoint:
                    return ToolResult(
                        success=False, output=None,
                        error="INJECT_FAULT requires 'env_id' and 'target_endpoint'.",
                    )
                env = self.builder.get_environment(env_id)
                if not env:
                    return ToolResult(success=False, output=None, error=f"Environment '{env_id}' not found.")
                fault = env.inject_chaos_fault(
                    target_endpoint=target_endpoint,
                    fault_type=fault_type,
                    parameters=parameters,
                )
                return ToolResult(success=True, output=fault)

            elif act == "TEARDOWN_ENV":
                if not env_id:
                    return ToolResult(success=False, output=None, error="TEARDOWN_ENV requires 'env_id'.")
                ok = self.builder.teardown_environment(env_id)
                return ToolResult(success=ok, output={"env_id": env_id, "terminated": ok})

            # ------------------------------------------------------------------
            # Autonomous Experiment Designer Operations
            # ------------------------------------------------------------------
            elif act == "FORMULATE_HYPOTHESIS":
                if not statement:
                    return ToolResult(
                        success=False, output=None,
                        error="FORMULATE_HYPOTHESIS requires 'statement'.",
                    )
                obj = MetricObjective[objective.upper()] if objective else MetricObjective.MINIMIZE_LATENCY
                hypo = self.designer.formulate_hypothesis(
                    statement=statement,
                    target_metric=target_metric,
                    objective=obj,
                    baseline_threshold=baseline_threshold,
                    expected_delta_percent=expected_delta_percent,
                    hypothesis_id=hypothesis_id,
                )
                return ToolResult(success=True, output=hypo.to_dict())

            elif act == "DESIGN_EXPERIMENT":
                if not hypothesis_id or not treatments:
                    return ToolResult(
                        success=False, output=None,
                        error="DESIGN_EXPERIMENT requires 'hypothesis_id' and 'treatments' list.",
                    )
                treatment_objs = [
                    ExperimentTreatment(
                        treatment_id=t.get("treatment_id", f"t-{i}"),
                        name=t.get("name", f"variant_{i}"),
                        parameters=t.get("parameters", {}),
                        is_control=t.get("is_control", False),
                    )
                    for i, t in enumerate(treatments)
                ]
                exp = self.designer.design_experiment(
                    hypothesis_id=hypothesis_id,
                    treatments=treatment_objs,
                    sample_size_per_variant=sample_size,
                    experiment_id=experiment_id,
                )
                return ToolResult(
                    success=True,
                    output={
                        "experiment_id": exp["experiment_id"],
                        "hypothesis_id": exp["hypothesis_id"],
                        "variants_count": len(treatment_objs),
                    },
                )

            elif act == "RUN_EXPERIMENT_LOOP":
                if not experiment_id:
                    return ToolResult(
                        success=False, output=None,
                        error="RUN_EXPERIMENT_LOOP requires 'experiment_id'.",
                    )
                # Default evaluation benchmark function for synthetic trials
                def default_eval_fn(t_params: Dict[str, Any]) -> Dict[str, float]:
                    base = t_params.get("base_latency", 100.0)
                    concurrency = t_params.get("concurrency", 1)
                    # Simulated latency function
                    sim_lat = max(10.0, base / math.sqrt(concurrency) + random.uniform(-5.0, 5.0))
                    return {"latency_ms": round(sim_lat, 2), "error_rate": 0.0}

                report = self.designer.execute_experiment_loop(
                    experiment_id=experiment_id,
                    execution_target_fn=default_eval_fn,
                    max_iterations=max_iterations,
                )
                return ToolResult(success=True, output=report.to_dict())

            # ------------------------------------------------------------------
            # Skill Evolution Graph Operations
            # ------------------------------------------------------------------
            elif act == "REGISTER_SKILL_DEPENDENCY":
                if not skill_name:
                    return ToolResult(
                        success=False, output=None,
                        error="REGISTER_SKILL_DEPENDENCY requires 'skill_name'.",
                    )
                dep_objs = []
                if dependencies:
                    for d in dependencies:
                        dtype = DependencyType[d.get("dependency_type", "TOOL").upper()]
                        dep_objs.append(
                            CapabilityDependency(
                                dependency_id=d.get("dependency_id", f"dep-{uuid.uuid4().hex[:6]}"),
                                name=d.get("name", "dep"),
                                dependency_type=dtype,
                                current_version=d.get("current_version", "1.0.0"),
                                signature_hash=d.get("signature_hash", ""),
                            )
                        )
                node = self.evolution_graph.register_skill_capability(
                    skill_name=skill_name,
                    version=version,
                    dependencies=dep_objs,
                    parameters=parameters,
                    parent_skill_id=parent_skill_id,
                    skill_id=skill_id,
                    mutation_notes=mutation_notes,
                )
                return ToolResult(success=True, output=node.to_dict())

            elif act == "NOTIFY_DEPENDENCY_UPDATE":
                if not dependency_id or not new_version:
                    return ToolResult(
                        success=False, output=None,
                        error="NOTIFY_DEPENDENCY_UPDATE requires 'dependency_id' and 'new_version'.",
                    )
                drifted = self.evolution_graph.notify_dependency_update(
                    dependency_id=dependency_id,
                    new_version=new_version,
                    new_signature_hash=new_signature_hash,
                )
                return ToolResult(
                    success=True,
                    output={"dependency_id": dependency_id, "drifted_skills": drifted},
                )

            elif act == "MUTATE_SKILL":
                if not skill_id or not new_parameters:
                    return ToolResult(
                        success=False, output=None,
                        error="MUTATE_SKILL requires 'skill_id' and 'new_parameters'.",
                    )
                mutated = self.evolution_graph.mutate_skill(
                    skill_id=skill_id,
                    new_parameters=new_parameters,
                    new_version=new_version,
                    mutation_notes=mutation_notes,
                )
                return ToolResult(success=True, output=mutated.to_dict())

            elif act == "PROMOTE_SKILL":
                if not skill_id:
                    return ToolResult(success=False, output=None, error="PROMOTE_SKILL requires 'skill_id'.")
                promoted = self.evolution_graph.benchmark_and_promote(
                    skill_id=skill_id,
                    benchmark_score=benchmark_score,
                    minimum_threshold=minimum_threshold,
                )
                return ToolResult(success=True, output=promoted.to_dict())

            elif act == "GET_EVOLUTION_LINEAGE":
                if not skill_id:
                    return ToolResult(success=False, output=None, error="GET_EVOLUTION_LINEAGE requires 'skill_id'.")
                lineage = self.evolution_graph.get_evolution_lineage(skill_id)
                return ToolResult(success=True, output=lineage)

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported action '{action}'.",
                )

        except Exception as exc:
            return ToolResult(
                success=False,
                output=None,
                error=f"Error executing action '{action}': {str(exc)}",
            )
