"""Milestone 19 Demonstration: AURIX Model Family Infrastructure.

Demonstrates:
1. AURIX Model Family Indexing: 10 specialized foundation & frontier models.
2. Dynamic LoRA Adapter Framework: Runtime hot-swapping and active scaling factor calculations.
3. Offline Distillation Pipeline: Teacher-student knowledge compression (APEX -> VECTOR/NOVA).
4. Native Foundation Model Generation: Routing intents to specialized models with mounted LoRAs.
5. Universal Tool Gateway Governed Execution via ModelFamilyTool.
"""

import sys
import os
import json

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.models.family import (
    AurixModelId,
    AurixModelRegistry,
)
from aurix.models.lora_switcher import (
    LoRAAdapterManager,
)
from aurix.models.distillation_harness import (
    OfflineDistillationHarness,
)
from aurix.models.providers.aurix_family_provider import (
    AurixModelFamilyProvider,
)
from aurix.models.base import ModelCapability, ModelRequest
from aurix.tools.model_family_tool import ModelFamilyTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def run_demo():
    print("================================================================================")
    print("AURIX MILESTONE 19: Model Family Infrastructure & LoRA Harness")
    print("================================================================================\n")

    registry = AurixModelRegistry()
    lora_manager = LoRAAdapterManager()
    harness = OfflineDistillationHarness(lora_manager=lora_manager)
    provider = AurixModelFamilyProvider(registry=registry, lora_manager=lora_manager)

    # 1. Model Family Architecture Index
    print("[1/5] Inspecting AURIX 10-Model Specialized Family Architecture")
    models = registry.list_models()
    print(f"      Total Models Indexed: {len(models)}")
    for m in models:
        caps = ", ".join(c.value for c in m.capabilities)
        print(f"      - {m.display_name:<26} [{m.parameter_scale:>17} | {m.context_window_tokens:>7} ctx] -> {m.primary_specialization}")

    # 2. Dynamic LoRA Adapter Hot-Swapping
    print("\n[2/5] Runtime LoRA Parameter Adapter Hot-Swapping")
    adapters = lora_manager.list_adapters()
    print(f"      Available Pre-Trained LoRA Adapters ({len(adapters)}):")
    for a in adapters:
        print(f"        * ID: {a.adapter_id:<22} Target: {a.target_model_id.value:<24} Scaling: {a.scaling_factor} (r={a.rank_r}, alpha={a.alpha})")

    # Mount LoRA to VECTOR
    sec_lora = "lora-sec-remediation"
    ok, msg = lora_manager.mount_adapter(sec_lora)
    print(f"      Mounting '{sec_lora}' -> Status: {ok}")
    print(f"      Result: {msg}")
    active_on_vector = lora_manager.get_mounted_adapter(AurixModelId.VECTOR)
    print(f"      Active Adapter on VECTOR: {active_on_vector.name if active_on_vector else 'None'}")

    # 3. Offline Teacher-Student Knowledge Distillation
    print("\n[3/5] Offline Teacher-Student Knowledge Distillation Pipeline")
    print("      Submitting Distillation Job: Teacher=ORIGIN (70B) -> Student=VECTOR (32B)...")
    job = harness.submit_job(
        teacher=AurixModelId.ORIGIN,
        student=AurixModelId.VECTOR,
        dataset_name="aurix-zero-day-cve-corpus",
        samples_count=5000,
        epochs=3,
        learning_rate=1.5e-4,
    )
    print(f"      Job Queued: ID={job.job_id}, Compression Ratio={job.compression_ratio:.2f}x")

    print("      Executing Distillation Training Epochs & Loss Decay Convergence...")
    finished_job = harness.execute_job(job.job_id)
    print(f"      Job Status       : [{finished_job.status.value}]")
    print(f"      Final Train Loss : {finished_job.train_loss:.4f}")
    print(f"      Final Val Loss   : {finished_job.val_loss:.4f}")
    print(f"      Exported LoRA ID : {finished_job.produced_lora_id}")

    # 4. Native Model Inference & Active Weight Generation
    print("\n[4/5] Dynamic Capability-Routed Generation with Active LoRAs")
    # Prompt 1: Code generation (routes to VECTOR with mounted LoRA)
    req_code = ModelRequest(
        prompt="Synthesize deterministic bounds checker for memory mapped IO registers",
        capability=ModelCapability.CODE_GENERATION,
    )
    resp_code = provider.generate(req_code)
    print("      [A] Code Request Routed:")
    print(f"          Model Engine : {resp_code.model_name}")
    print(f"          Output Content: \"{resp_code.content}\"")

    # Prompt 2: Fast inference (routes to NOVA)
    req_fast = ModelRequest(
        prompt="Quick ACK check for incoming telemetry packet",
        capability=ModelCapability.FAST_INFERENCE,
    )
    resp_fast = provider.generate(req_fast)
    print("      [B] Fast Edge Request Routed:")
    print(f"          Model Engine : {resp_fast.model_name}")
    print(f"          Tokens Prompt: {resp_fast.tokens_prompt}, Completion: {resp_fast.tokens_completion}")

    # 5. Universal Tool Gateway Integration
    print("\n[5/5] Governed Universal Tool Gateway Adapter Execution")
    tool = ModelFamilyTool(
        registry=registry,
        lora_manager=lora_manager,
        distillation_harness=harness,
        provider=provider,
    )
    gateway = UniversalToolGateway()
    gateway.register_tool(tool)

    req_profile = ToolRequest(
        tool_name="model_family",
        arguments={"action": "GET_MODEL_PROFILE", "model_id": "aurix-origin-70b"},
    )
    gw_res = gateway.execute_request(req_profile)
    print(f"      Gateway Profile Query Success: {gw_res.success}")
    dna_dict = gw_res.output["model_dna"]
    print(f"      Model Profile: {dna_dict['display_name']} ({dna_dict['parameter_scale']})")
    print(f"      Context Window: {dna_dict['context_window_tokens']} tokens")
    print(f"      Latency Baseline: {dna_dict['latency_profile_ms']} ms")

    print("\n================================================================================")
    print("AURIX MILESTONE 19 COMPLETED SUCCESSFULLY: MODEL FAMILY HARNESS OPERATIONAL")
    print("================================================================================")


if __name__ == "__main__":
    run_demo()
