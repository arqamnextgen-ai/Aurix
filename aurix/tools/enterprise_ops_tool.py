"""Universal Tool Gateway adapter for Milestone 43: Autonomous Enterprise Operations Mesh."""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

from aurix.security.risk_tiers import RiskTier
from aurix.tools.base import BaseTool, ToolMetadata, ToolRequest, ToolResult, VerificationResult
from aurix.enterprise.ops_mesh import (
    AutonomousEnterpriseOpsMesh,
    EnterpriseTenant,
    TenantTier,
    SLAParameter,
)
from aurix.enterprise.autonomous_governance import (
    AutonomousGovernanceEngine,
    ComplianceStandard,
    InterOrgContract,
)


class AurixEnterpriseOpsTool(BaseTool):
    """Governed Universal Tool Gateway interface for Autonomous Enterprise Operations Mesh."""

    name = "enterprise_ops_core"
    description = (
        "Autonomous enterprise operations mesh, multi-tenant SLA monitoring, "
        "self-healing remediation, and regulatory compliance contracts."
    )
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(
        self,
        ops_mesh: Optional[AutonomousEnterpriseOpsMesh] = None,
        governance_engine: Optional[AutonomousGovernanceEngine] = None,
    ) -> None:
        self.ops_mesh = ops_mesh or AutonomousEnterpriseOpsMesh()
        self.governance = governance_engine or AutonomousGovernanceEngine()

        # Seed sample enterprise tenants if empty
        if not self.ops_mesh._tenants:
            self._seed_default_enterprise()

    def _seed_default_enterprise(self) -> None:
        tenant_a = EnterpriseTenant(
            tenant_id="tenant-aurix-fintech",
            organization_name="Aurix Global FinTech Corp",
            tier=TenantTier.ENTERPRISE_PLATINUM,
            sla_target=SLAParameter(min_availability_pct=99.99, max_p99_latency_ms=40.0),
        )
        tenant_b = EnterpriseTenant(
            tenant_id="tenant-aurix-biomed",
            organization_name="Aurix BioMed Research Institute",
            tier=TenantTier.ENTERPRISE_GOLD,
            sla_target=SLAParameter(min_availability_pct=99.95, max_p99_latency_ms=60.0),
        )
        self.ops_mesh.register_tenant(tenant_a)
        self.ops_mesh.register_tenant(tenant_b)

        contract = InterOrgContract(
            contract_id="contract-fintech-biomed-001",
            source_tenant_id="tenant-aurix-fintech",
            target_tenant_id="tenant-aurix-biomed",
            governing_standards=[ComplianceStandard.SOC2_TYPE2, ComplianceStandard.GDPR_ARTICLE_32],
            max_payload_size_mb=250.0,
            allowed_jurisdictions=["US", "EU"],
        )
        self.governance.register_contract(contract)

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

        act = action or params.get("action", "mesh_overview")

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
                verification_result=VerificationResult(verified=True, verified_by="enterprise_ops_dry_run"),
            )

        if act == "evaluate_sla":
            tenant_id = params.get("tenant_id", "tenant-aurix-fintech")
            res = self.ops_mesh.evaluate_sla_health(tenant_id)
            compliant = res.get("sla_compliant", False)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=res,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=compliant,
                    verified_by="enterprise_sla_auditor",
                    details=res,
                ),
            )

        elif act == "trigger_remediation":
            tenant_id = params.get("tenant_id", "tenant-aurix-fintech")
            breach_metric = params.get("breach_metric", "p99_latency")
            rem_res = self.ops_mesh.trigger_autonomous_remediation(tenant_id, breach_metric)
            success = rem_res.get("remediation_applied", False)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=success,
                output=rem_res,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=success,
                    verified_by="enterprise_remediation_engine",
                    details=rem_res,
                ),
            )

        elif act == "audit_compliance":
            tenant_id = params.get("tenant_id", "tenant-aurix-fintech")
            std_str = params.get("standard", "soc2_type2")
            std = ComplianceStandard(std_str)
            evidence = params.get("evidence", {
                "audit_logs_enabled": True,
                "encryption_at_rest": True,
            })
            audit_res = self.governance.audit_compliance(tenant_id, std, evidence)
            compliant = audit_res.get("compliant", False)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=compliant,
                output=audit_res,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=compliant,
                    verified_by="enterprise_compliance_governor",
                    details=audit_res,
                ),
            )

        elif act == "authorize_transfer":
            contract_id = params.get("contract_id", "contract-fintech-biomed-001")
            payload_mb = float(params.get("payload_size_mb", 50.0))
            jurisdiction = params.get("target_jurisdiction", "US")
            encrypted = bool(params.get("encrypted", True))

            xfer_res = self.governance.authorize_cross_org_transfer(
                contract_id=contract_id,
                payload_size_mb=payload_mb,
                target_jurisdiction=jurisdiction,
                encrypted=encrypted,
            )
            auth_ok = xfer_res.get("authorized", False)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=auth_ok,
                output=xfer_res,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=auth_ok,
                    verified_by="enterprise_contract_enforcer",
                    details=xfer_res,
                ),
            )

        elif act == "mesh_overview":
            overview = self.ops_mesh.get_mesh_overview()
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=overview,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="enterprise_mesh_overview",
                    details={"total_tenants": overview["total_tenants"]},
                ),
            )

        latency = (time.perf_counter() - start_time) * 1000.0
        return ToolResult(
            success=False,
            output=None,
            error=f"Unknown action '{act}'",
            execution_time_ms=latency,
            verification_result=VerificationResult(verified=False, verified_by="enterprise_ops_core"),
        )
