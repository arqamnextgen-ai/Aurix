"""Universal Tool Gateway adapter for Simulation & Digital Environments.

Provides governed access to Digital Twin management, counterfactual "What-If"
action simulation, chaos fault injection, and synthetic data generation.
"""

from typing import Any, Dict, List, Optional
import uuid

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.simulation.digital_twin import (
    DigitalTwinEnvironment,
    TwinService,
    ServiceHealth,
)
from aurix.simulation.counterfactual import (
    CounterfactualSimulator,
    ProposedActionType,
)
from aurix.simulation.failure_laboratory import (
    FailureLaboratory,
    FaultType,
    FaultInjectionSpec,
)
from aurix.simulation.synthetic_data import SyntheticDataGenerator


class SimulationTool(BaseTool):
    """Tool adapter for Digital Twin environments, counterfactuals, and chaos simulation."""

    name = "simulation"
    description = (
        "Manages Digital Twin environments, simulates 'What-If' counterfactual impacts, "
        "injects chaos faults, and generates synthetic stress datasets before production execution."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        digital_twin: Optional[DigitalTwinEnvironment] = None,
        counterfactual_sim: Optional[CounterfactualSimulator] = None,
        failure_lab: Optional[FailureLaboratory] = None,
        data_generator: Optional[SyntheticDataGenerator] = None,
    ):
        self.digital_twin = digital_twin or DigitalTwinEnvironment()
        self.counterfactual_sim = counterfactual_sim or CounterfactualSimulator(base_twin=self.digital_twin)
        self.failure_lab = failure_lab or FailureLaboratory()
        self.data_generator = data_generator or SyntheticDataGenerator()

    def execute(
        self,
        action: str,
        service_id: Optional[str] = None,
        service_name: Optional[str] = None,
        version: Optional[str] = None,
        replicas: int = 2,
        dependencies: Optional[List[str]] = None,
        snapshot_name: Optional[str] = None,
        scenario_name: Optional[str] = None,
        action_type: Optional[str] = None,
        target_service_id: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
        fault_type: Optional[str] = None,
        intensity: float = 0.5,
        duration_seconds: float = 30.0,
        data_type: Optional[str] = None,
        count: int = 5,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes simulation operations."""
        act = action.upper()

        try:
            if act == "REGISTER_SERVICE":
                if not service_id or not service_name:
                    return ToolResult(
                        success=False, output=None,
                        error="REGISTER_SERVICE requires 'service_id' and 'service_name'.",
                    )
                svc = TwinService(
                    service_id=service_id,
                    name=service_name,
                    version=version or "v1.0.0",
                    replicas=replicas,
                    dependencies=dependencies or [],
                )
                self.digital_twin.register_service(svc)
                return ToolResult(success=True, output=svc.to_dict())

            elif act == "CREATE_SNAPSHOT":
                snap_id = snapshot_name or f"snap-{uuid.uuid4().hex[:6]}"
                self.digital_twin.create_snapshot(snap_id)
                return ToolResult(success=True, output={"snapshot_created": snap_id})

            elif act == "RESTORE_SNAPSHOT":
                if not snapshot_name:
                    return ToolResult(
                        success=False, output=None,
                        error="RESTORE_SNAPSHOT requires 'snapshot_name'.",
                    )
                ok = self.digital_twin.restore_snapshot(snapshot_name)
                return ToolResult(success=ok, output={"restored": ok, "snapshot": snapshot_name})

            elif act == "SIMULATE_ACTION":
                if not scenario_name or not action_type or not target_service_id:
                    return ToolResult(
                        success=False, output=None,
                        error="SIMULATE_ACTION requires 'scenario_name', 'action_type', and 'target_service_id'.",
                    )
                atype = ProposedActionType[action_type.upper()]
                outcome = self.counterfactual_sim.simulate_action(
                    scenario_name=scenario_name,
                    action_type=atype,
                    target_service_id=target_service_id,
                    parameters=parameters,
                )
                return ToolResult(success=True, output=outcome.to_dict())

            elif act == "INJECT_FAULT":
                if not fault_type or not target_service_id:
                    return ToolResult(
                        success=False, output=None,
                        error="INJECT_FAULT requires 'fault_type' and 'target_service_id'.",
                    )
                ftype = FaultType[fault_type.upper()]
                spec = FaultInjectionSpec(
                    fault_id=f"fault-{uuid.uuid4().hex[:6]}",
                    fault_type=ftype,
                    target_service_id=target_service_id,
                    intensity=intensity,
                    duration_seconds=duration_seconds,
                )
                result = self.failure_lab.inject_fault(spec, self.digital_twin)
                return ToolResult(success=True, output=result.to_dict())

            elif act == "GENERATE_SYNTHETIC_DATA":
                dtype = (data_type or "USERS").upper()
                if dtype == "USERS":
                    data = self.data_generator.generate_users(count=count)
                elif dtype == "TRANSACTIONS":
                    data = self.data_generator.generate_payment_transactions(count=count)
                elif dtype == "API_REQUESTS":
                    data = self.data_generator.generate_api_stress_payloads(count=count)
                else:
                    return ToolResult(
                        success=False, output=None,
                        error=f"Unsupported synthetic data_type '{data_type}'. Use USERS, TRANSACTIONS, or API_REQUESTS.",
                    )
                return ToolResult(success=True, output={"data_type": dtype, "count": len(data), "records": data})

            elif act == "GET_TOPOLOGY":
                summary = self.digital_twin.get_topology_summary()
                return ToolResult(success=True, output=summary)

            elif act == "RESILIENCE_AUDIT":
                audit = self.failure_lab.get_resilience_audit()
                return ToolResult(success=True, output=audit)

            else:
                return ToolResult(
                    success=False, output=None,
                    error=f"Unsupported simulation action '{action}'.",
                )

        except Exception as exc:
            return ToolResult(success=False, output=None, error=f"Error executing '{action}': {str(exc)}")
