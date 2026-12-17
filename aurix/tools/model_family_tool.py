"""Universal Tool Gateway adapter for AURIX Model Family Infrastructure.

Provides governed runtime access to the 10-model specialized family,
LoRA adapter hot-swapping, and offline teacher-student distillation pipelines.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.models.base import ModelCapability, ModelRequest
from aurix.models.family import AurixModelId, AurixModelRegistry
from aurix.models.lora_switcher import LoRAAdapterManager
from aurix.models.distillation_harness import OfflineDistillationHarness
from aurix.models.providers.aurix_family_provider import AurixModelFamilyProvider


class ModelFamilyTool(BaseTool):
    """Tool adapter for AURIX Model Family inspection, LoRA switching, and distillation."""

    name = "model_family"
    description = (
        "Inspects and controls the 10-model specialized AURIX Foundation Family "
        "(ORIGIN, NOVA, QUANTA, SPECTRA, VECTOR, GENESIS, SYNAPSE, ENTROPY, EPOCH, APEX), "
        "swaps LoRA parameter adapters at runtime, and runs teacher-student distillation pipelines."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(
        self,
        registry: Optional[AurixModelRegistry] = None,
        lora_manager: Optional[LoRAAdapterManager] = None,
        distillation_harness: Optional[OfflineDistillationHarness] = None,
        provider: Optional[AurixModelFamilyProvider] = None,
    ):
        self.registry = registry or AurixModelRegistry()
        self.lora_manager = lora_manager or LoRAAdapterManager()
        self.distillation_harness = distillation_harness or OfflineDistillationHarness(lora_manager=self.lora_manager)
        self.provider = provider or AurixModelFamilyProvider(registry=self.registry, lora_manager=self.lora_manager)

    def execute(
        self,
        action: str,
        model_id: Optional[str] = None,
        adapter_id: Optional[str] = None,
        teacher_model: Optional[str] = None,
        student_model: Optional[str] = None,
        dataset_name: Optional[str] = None,
        epochs: int = 3,
        job_id: Optional[str] = None,
        prompt: Optional[str] = None,
        capability: Optional[str] = None,
        max_tokens: int = 256,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes a model family, LoRA switching, or distillation action."""
        action_upper = action.strip().upper()

        if action_upper == "LIST_MODELS":
            models = self.registry.list_models()
            return ToolResult(
                success=True,
                output={
                    "total_models": len(models),
                    "models": [m.to_dict() for m in models],
                },
            )

        elif action_upper == "GET_MODEL_PROFILE":
            if not model_id:
                return ToolResult(success=False, output=None, error="model_id parameter is required.")
            try:
                m_enum = AurixModelId(model_id)
            except ValueError:
                return ToolResult(success=False, output=None, error=f"Invalid model_id '{model_id}'.")

            dna = self.registry.get_model(m_enum)
            active_adapter = self.lora_manager.get_mounted_adapter(m_enum)

            return ToolResult(
                success=True,
                output={
                    "model_dna": dna.to_dict() if dna else None,
                    "active_lora_adapter": active_adapter.to_dict() if active_adapter else None,
                },
            )

        elif action_upper == "LIST_LORA_ADAPTERS":
            target_enum = None
            if model_id:
                try:
                    target_enum = AurixModelId(model_id)
                except ValueError:
                    pass
            adapters = self.lora_manager.list_adapters(target_enum)
            return ToolResult(
                success=True,
                output={
                    "count": len(adapters),
                    "adapters": [a.to_dict() for a in adapters],
                },
            )

        elif action_upper == "MOUNT_LORA_ADAPTER":
            if not adapter_id:
                return ToolResult(success=False, output=None, error="adapter_id parameter is required.")

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "MOUNT_LORA_ADAPTER", "adapter_id": adapter_id},
                    dry_run=True,
                )

            ok, msg = self.lora_manager.mount_adapter(adapter_id)
            return ToolResult(
                success=ok,
                output={"mounted": ok, "message": msg},
                error=None if ok else msg,
            )

        elif action_upper == "DETACH_LORA_ADAPTER":
            if not model_id:
                return ToolResult(success=False, output=None, error="model_id parameter is required.")
            try:
                m_enum = AurixModelId(model_id)
            except ValueError:
                return ToolResult(success=False, output=None, error=f"Invalid model_id '{model_id}'.")

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "DETACH_LORA_ADAPTER", "model_id": model_id},
                    dry_run=True,
                )

            ok, msg = self.lora_manager.detach_adapter(m_enum)
            return ToolResult(
                success=ok,
                output={"detached": ok, "message": msg},
                error=None if ok else msg,
            )

        elif action_upper == "SUBMIT_DISTILLATION_JOB":
            if not teacher_model or not student_model:
                return ToolResult(
                    success=False,
                    output=None,
                    error="teacher_model and student_model parameters are required.",
                )
            try:
                t_enum = AurixModelId(teacher_model)
                s_enum = AurixModelId(student_model)
            except ValueError as e:
                return ToolResult(success=False, output=None, error=f"Invalid model id: {e}")

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "SUBMIT_DISTILLATION_JOB", "teacher": teacher_model, "student": student_model},
                    dry_run=True,
                )

            job = self.distillation_harness.submit_job(
                teacher=t_enum,
                student=s_enum,
                dataset_name=dataset_name or "aurix-code-security-v1",
                epochs=epochs,
            )
            return ToolResult(
                success=True,
                output={"job": job.to_dict()},
            )

        elif action_upper == "RUN_DISTILLATION_JOB":
            if not job_id:
                return ToolResult(success=False, output=None, error="job_id parameter is required.")

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "RUN_DISTILLATION_JOB", "job_id": job_id},
                    dry_run=True,
                )

            try:
                job = self.distillation_harness.execute_job(job_id)
                return ToolResult(
                    success=True,
                    output={"job": job.to_dict()},
                )
            except KeyError as e:
                return ToolResult(success=False, output=None, error=str(e))

        elif action_upper == "GENERATE":
            prompt_str = prompt or "Analyze zero-trust kernel boundaries."
            cap_enum = ModelCapability.REASONING
            if capability:
                try:
                    cap_enum = ModelCapability(capability.strip().upper())
                except ValueError:
                    pass

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "prompt": prompt_str, "capability": cap_enum.value},
                    dry_run=True,
                )

            req = ModelRequest(
                prompt=prompt_str,
                capability=cap_enum,
                max_tokens=max_tokens,
            )
            resp = self.provider.generate(req)
            return ToolResult(
                success=True,
                output={
                    "model_name": resp.model_name,
                    "content": resp.content,
                    "tokens_prompt": resp.tokens_prompt,
                    "tokens_completion": resp.tokens_completion,
                },
            )

        else:
            return ToolResult(
                success=False,
                output=None,
                error=(
                    f"Unknown action '{action}'. Supported actions: "
                    f"LIST_MODELS, GET_MODEL_PROFILE, LIST_LORA_ADAPTERS, "
                    f"MOUNT_LORA_ADAPTER, DETACH_LORA_ADAPTER, "
                    f"SUBMIT_DISTILLATION_JOB, RUN_DISTILLATION_JOB, GENERATE."
                ),
            )
