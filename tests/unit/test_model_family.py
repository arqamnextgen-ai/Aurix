"""Unit tests for Milestone 19: AURIX Model Family Infrastructure."""

import pytest
from aurix.models.base import ModelCapability, ModelRequest
from aurix.models.family import (
    AurixModelId,
    ModelDNA,
    AurixModelRegistry,
)
from aurix.models.lora_switcher import (
    LoRAAdapter,
    LoRAAdapterManager,
)
from aurix.models.distillation_harness import (
    DistillationJob,
    DistillationStatus,
    OfflineDistillationHarness,
)
from aurix.models.providers.aurix_family_provider import AurixModelFamilyProvider
from aurix.tools.model_family_tool import ModelFamilyTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def test_aurix_model_registry_10_models():
    registry = AurixModelRegistry()
    models = registry.list_models()
    assert len(models) == 10

    expected_ids = {m.value for m in AurixModelId}
    actual_ids = {m.model_id.value for m in models}
    assert expected_ids == actual_ids

    # Check ORIGIN master reasoning
    origin = registry.get_model(AurixModelId.ORIGIN)
    assert origin.display_name == "AURIX ORIGIN"
    assert origin.parameter_scale == "70B"
    assert ModelCapability.REASONING in origin.capabilities

    # Check EPOCH 1M token context
    epoch = registry.get_model(AurixModelId.EPOCH)
    assert epoch.context_window_tokens == 1000000

    # Capability lookup
    vision_models = registry.find_by_capability(ModelCapability.VISION)
    assert any(m.model_id == AurixModelId.SPECTRA for m in vision_models)


def test_lora_adapter_switching():
    manager = LoRAAdapterManager()
    adapters = manager.list_adapters()
    assert len(adapters) >= 3

    # Register new adapter
    new_lora = manager.register_adapter(
        name="Quantum Cryptography Adapter",
        target_model_id=AurixModelId.QUANTA,
        rank_r=32,
        alpha=64.0,
    )
    assert new_lora.scaling_factor == 2.0
    assert new_lora.is_mounted is False

    # Mount adapter to target model
    ok, msg = manager.mount_adapter(new_lora.adapter_id)
    assert ok is True
    assert new_lora.is_mounted is True
    assert manager.get_mounted_adapter(AurixModelId.QUANTA).adapter_id == new_lora.adapter_id

    # Detach adapter
    ok, msg = manager.detach_adapter(AurixModelId.QUANTA)
    assert ok is True
    assert new_lora.is_mounted is False
    assert manager.get_mounted_adapter(AurixModelId.QUANTA) is None


def test_offline_distillation_harness():
    lora_manager = LoRAAdapterManager()
    harness = OfflineDistillationHarness(lora_manager=lora_manager)

    job = harness.submit_job(
        teacher=AurixModelId.APEX,
        student=AurixModelId.NOVA,
        dataset_name="aurix-rapid-reasoning-v1",
        epochs=3,
    )
    assert job.status == DistillationStatus.QUEUED
    assert job.compression_ratio > 1.0

    # Execute distillation job
    finished_job = harness.execute_job(job.job_id)
    assert finished_job.status == DistillationStatus.COMPLETED
    assert finished_job.val_loss < 1.50
    assert finished_job.produced_lora_id is not None

    # Check produced LoRA exists in manager
    produced_lora = lora_manager._adapters.get(finished_job.produced_lora_id)
    assert produced_lora is not None
    assert produced_lora.target_model_id == AurixModelId.NOVA


def test_aurix_model_family_provider_generation():
    registry = AurixModelRegistry()
    lora_manager = LoRAAdapterManager()
    provider = AurixModelFamilyProvider(registry=registry, lora_manager=lora_manager)

    # 1. Code generation routes to VECTOR
    code_req = ModelRequest(
        prompt="Write a thread-safe mutex ring buffer in Rust",
        capability=ModelCapability.CODE_GENERATION,
    )
    resp = provider.generate(code_req)
    assert AurixModelId.VECTOR.value in resp.model_name
    assert resp.tokens_completion > 0

    # 2. Vision routes to SPECTRA
    vision_req = ModelRequest(
        prompt="Ground button coordinates on 4K UI screenshot",
        capability=ModelCapability.VISION,
    )
    resp = provider.generate(vision_req)
    assert AurixModelId.SPECTRA.value in resp.model_name

    # 3. Mount LoRA onto VECTOR and check response
    sec_lora = "lora-sec-remediation"
    lora_manager.mount_adapter(sec_lora)
    resp_with_lora = provider.generate(code_req)
    assert "Zero-Trust Security" in resp_with_lora.model_name


def test_model_family_tool_and_gateway():
    tool = ModelFamilyTool()
    gateway = UniversalToolGateway()
    gateway.register_tool(tool)

    # 1. List models
    res_list = tool.execute(action="LIST_MODELS")
    assert res_list.success is True
    assert res_list.output["total_models"] == 10

    # 2. Get profile
    res_prof = tool.execute(action="GET_MODEL_PROFILE", model_id="aurix-origin-70b")
    assert res_prof.success is True
    assert res_prof.output["model_dna"]["parameter_scale"] == "70B"

    # 3. Mount LoRA adapter
    res_mount = tool.execute(action="MOUNT_LORA_ADAPTER", adapter_id="lora-sec-remediation")
    assert res_mount.success is True

    # 4. Generate with mounted adapter
    res_gen = tool.execute(
        action="GENERATE",
        prompt="Synthesize AST validator",
        capability="CODE_GENERATION",
    )
    assert res_gen.success is True
    assert "Zero-Trust Security" in res_gen.output["model_name"]

    # 5. Distillation job flow via gateway
    req = ToolRequest(
        tool_name="model_family",
        arguments={
            "action": "SUBMIT_DISTILLATION_JOB",
            "teacher_model": "aurix-origin-70b",
            "student_model": "aurix-vector-code-32b",
            "dataset_name": "kernel-security-eval",
            "epochs": 2,
        },
    )
    gw_res = gateway.execute_request(req)
    assert gw_res.success is True
    job_id = gw_res.output["job"]["job_id"]

    # Run distillation job
    run_req = ToolRequest(
        tool_name="model_family",
        arguments={"action": "RUN_DISTILLATION_JOB", "job_id": job_id},
    )
    gw_run_res = gateway.execute_request(run_req)
    assert gw_run_res.success is True
    assert gw_run_res.output["job"]["status"] == "COMPLETED"
