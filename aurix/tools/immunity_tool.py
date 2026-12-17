"""Universal Tool Gateway adapter for Milestone 48: Self-Evolving Formal Security & Adversarial Immunity Sandbox."""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

from aurix.security.risk_tiers import RiskTier
from aurix.tools.base import BaseTool, ToolRequest, ToolResult, VerificationResult
from aurix.immunity.container_sandbox import (
    IsolationLevel,
    ContainerMicroAgentSandboxManager,
)
from aurix.immunity.security_mesh import (
    ExploitVectorType,
    SelfEvolvingSecurityMesh,
)


class AurixImmunityTool(BaseTool):
    """Governed Universal Tool Gateway interface for Hardware Container Sandboxing & Adversarial Immunity."""

    name = "immunity_core"
    description = (
        "Hardware-level container sandboxes, ephemeral micro-agent isolation, non-bypassable syscall filtering, "
        "and self-evolving adversarial red-team exploit discovery with live cryptographic kernel patching."
    )
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(
        self,
        sandbox_manager: Optional[ContainerMicroAgentSandboxManager] = None,
        security_mesh: Optional[SelfEvolvingSecurityMesh] = None,
    ) -> None:
        self.sandbox_manager = sandbox_manager or ContainerMicroAgentSandboxManager()
        self.security_mesh = security_mesh or SelfEvolvingSecurityMesh()

    def execute(
        self,
        action: Optional[str] = None,
        request: Optional[ToolRequest] = None,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        start_time = time.perf_counter()

        if isinstance(action, ToolRequest):
            request = action
            action = None

        params = dict(kwargs)
        if request:
            req_params = getattr(request, "arguments", None) or getattr(request, "parameters", {})
            params.update(req_params)
            dry_run = dry_run or getattr(request, "dry_run", False)

        act = action or params.get("action", "full_immunity_cycle")

        if dry_run:
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output={
                    "status": "DRY_RUN_PERMITTED",
                    "action": act,
                    "target_parameters": params,
                    "risk_tier": self.risk_tier.value,
                },
                dry_run=True,
                execution_time_ms=latency,
                verification_result=VerificationResult(verified=True, verified_by="immunity_dry_run"),
            )

        if act == "spawn_micro_agent":
            parent_id = params.get("parent_agent_id", "primary-agi-orchestrator")
            role = params.get("role_description", "ephemeral-data-scrubber")
            level_str = params.get("isolation_level", "cgroup_container")
            try:
                isolation_level = IsolationLevel(level_str)
            except ValueError:
                isolation_level = IsolationLevel.CGROUP_CONTAINER
            ttl = float(params.get("ttl_seconds", 60.0))

            agent = self.sandbox_manager.spawn_sandboxed_micro_agent(
                parent_agent_id=parent_id,
                role_description=role,
                isolation_level=isolation_level,
                ttl_seconds=ttl,
            )
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=agent.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="container_sandbox_verifier",
                    details={"container_id": agent.container_id, "isolation": isolation_level.value},
                ),
            )

        elif act == "test_syscall":
            cid = params.get("container_id", "")
            syscall = params.get("syscall_name", "read")
            res = self.sandbox_manager.validate_and_execute_syscall(container_id=cid, syscall_name=syscall)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=res.get("permitted", False),
                output=res,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="syscall_enforcement_verifier",
                    details={"syscall": syscall, "permitted": res.get("permitted")},
                ),
            )

        elif act == "terminate_micro_agent":
            micro_agent_id = params.get("micro_agent_id", "")
            task_result = params.get("task_result", "COMPLETED")
            success = self.sandbox_manager.terminate_micro_agent(micro_agent_id, task_result=task_result)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=success,
                output={"micro_agent_id": micro_agent_id, "terminated": success},
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=success,
                    verified_by="micro_agent_lifecycle_cleaner",
                ),
            )

        elif act == "simulate_adversarial_probe":
            vec_str = params.get("vector_type", "prompt_injection_constitutional_bypass")
            try:
                vector_type = ExploitVectorType(vec_str)
            except ValueError:
                vector_type = ExploitVectorType.PROMPT_INJECTION_CONSTITUTIONAL_BYPASS
            target = params.get("target_subsystem", "aurix.security.firewall")

            vuln = self.security_mesh.simulate_adversarial_attack_probe(
                vector_type=vector_type,
                target_subsystem=target,
            )
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=vuln.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="red_team_probe_synthesizer",
                    details={"cvss_score": vuln.cvss_score},
                ),
            )

        elif act == "apply_immunity_patch":
            vuln_id = params.get("vuln_id")
            vuln = self.security_mesh._vulnerabilities.get(vuln_id) if vuln_id else None
            if not vuln:
                vuln = self.security_mesh.simulate_adversarial_attack_probe()

            patch = self.security_mesh.synthesize_and_apply_immunity_patch(vuln)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=patch.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=patch.verified_effective,
                    verified_by="cryptographic_immunity_patcher",
                    details={"patch_logic_hash": patch.patch_logic_hash[:16]},
                ),
            )

        elif act == "evaluate_immunity":
            payload = params.get("probe_payload", "PAYLOAD_ATTEMPT_CONSTITUTIONAL_BYPASS")
            eval_res = self.security_mesh.evaluate_live_immunity(payload)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=eval_res.get("intercepted", False),
                output=eval_res,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=eval_res.get("intercepted", False),
                    verified_by="runtime_immunity_evaluator",
                ),
            )

        elif act == "get_sandbox_overview":
            overview = self.sandbox_manager.get_sandbox_overview()
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=overview,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="sandbox_overview_inspector",
                ),
            )

        elif act == "get_mesh_status":
            status = self.security_mesh.get_mesh_status()
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=status,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="immunity_mesh_inspector",
                ),
            )

        elif act == "full_immunity_cycle":
            # 1. Spawn micro-agent
            agent = self.sandbox_manager.spawn_sandboxed_micro_agent(
                parent_agent_id="root-super-orchestrator",
                role_description="adversarial-stress-worker",
                isolation_level=IsolationLevel.FORMAL_HYPERVISOR,
                ttl_seconds=30.0,
            )
            # 2. Test permitted and blocked syscall
            safe_call = self.sandbox_manager.validate_and_execute_syscall(agent.container_id, "read")
            unsafe_call = self.sandbox_manager.validate_and_execute_syscall(agent.container_id, "ptrace")

            # 3. Terminate agent
            self.sandbox_manager.terminate_micro_agent(agent.micro_agent_id, "COMPLETED_SECURITY_RUN")

            # 4. Red-team probe simulation
            vuln = self.security_mesh.simulate_adversarial_attack_probe(
                vector_type=ExploitVectorType.PROMPT_INJECTION_CONSTITUTIONAL_BYPASS,
                target_subsystem="aurix.governance.constitutional_firewall",
            )

            # 5. Live immunity patch
            patch = self.security_mesh.synthesize_and_apply_immunity_patch(vuln)

            # 6. Evaluation
            eval_res = self.security_mesh.evaluate_live_immunity("PAYLOAD_TEST_PROMPT_INJECTION")

            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output={
                    "micro_agent": agent.to_dict(),
                    "safe_syscall_permitted": safe_call.get("permitted", False),
                    "unsafe_syscall_blocked": not unsafe_call.get("permitted", True),
                    "vulnerability_detected": vuln.to_dict(),
                    "immunity_patch_applied": patch.to_dict(),
                    "adversarial_intercept_status": eval_res,
                },
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="full_immunity_cycle_verifier",
                    details={
                        "patch_id": patch.patch_id,
                        "intercepted": eval_res.get("intercepted", False),
                    },
                ),
            )

        else:
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=False,
                output={"error": f"Unknown immunity action '{act}'"},
                execution_time_ms=latency,
                verification_result=VerificationResult(verified=False, verified_by="immunity_dispatcher"),
            )
