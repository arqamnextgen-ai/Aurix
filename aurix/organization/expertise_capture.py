"""Human Expertise Capture Subsystem for AURIX.

Enables interactive human screen, CLI, code, and workflow demonstration capture,
automated parameterization and invariant extraction, declarative skill compilation,
and simulated replay in isolated sandbox environments.
"""

from enum import Enum
import re
import time
import uuid
from typing import Any, Dict, List, Optional, Set
from pydantic import BaseModel, Field


class ActionType(str, Enum):
    """Categorization of demonstrated actions."""
    SHELL_COMMAND = "SHELL_COMMAND"
    FILE_EDIT = "FILE_EDIT"
    UI_ACTION = "UI_ACTION"
    API_CALL = "API_CALL"
    GIT_OPERATION = "GIT_OPERATION"
    VERIFICATION_STEP = "VERIFICATION_STEP"
    DECISION_POINT = "DECISION_POINT"
    MANUAL_STEP = "MANUAL_STEP"


class DemonstrationStep(BaseModel):
    """A discrete recorded action within a human demonstration."""
    step_id: str
    action_type: ActionType
    target: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    description: str = ""
    preconditions: List[str] = Field(default_factory=list)
    postconditions: List[str] = Field(default_factory=list)
    timestamp: float = Field(default_factory=time.time)
    error_recovery: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "step_id": self.step_id,
            "action_type": self.action_type.value,
            "target": self.target,
            "parameters": self.parameters,
            "description": self.description,
            "preconditions": self.preconditions,
            "postconditions": self.postconditions,
            "timestamp": self.timestamp,
            "error_recovery": self.error_recovery,
        }


class CapturedDemonstration(BaseModel):
    """Complete workflow demonstration recorded from human actions."""
    demo_id: str
    title: str
    author: str
    goal: str
    domain: str = "DevOps"
    steps: List[DemonstrationStep] = Field(default_factory=list)
    captured_environment: Dict[str, Any] = Field(default_factory=dict)
    status: str = "RECORDING"
    created_at: float = Field(default_factory=time.time)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "demo_id": self.demo_id,
            "title": self.title,
            "author": self.author,
            "goal": self.goal,
            "domain": self.domain,
            "step_count": len(self.steps),
            "steps": [s.to_dict() for s in self.steps],
            "captured_environment": self.captured_environment,
            "status": self.status,
            "created_at": self.created_at,
            "metadata": self.metadata,
        }


class ExpertiseCaptureRecorder:
    """Manages active capture sessions recording human demonstrations."""

    def __init__(self) -> None:
        self.sessions: Dict[str, CapturedDemonstration] = {}

    def start_session(
        self,
        title: str,
        goal: str,
        author: str = "lead_engineer",
        domain: str = "DevOps",
        demo_id: Optional[str] = None,
        environment: Optional[Dict[str, Any]] = None,
    ) -> CapturedDemonstration:
        """Starts an interactive capture recording session."""
        did = demo_id or f"demo-{uuid.uuid4().hex[:8]}"
        demo = CapturedDemonstration(
            demo_id=did,
            title=title,
            goal=goal,
            author=author,
            domain=domain,
            captured_environment=environment or {"os": "linux", "arch": "x86_64"},
            status="RECORDING",
        )
        self.sessions[did] = demo
        return demo

    def record_step(
        self,
        demo_id: str,
        action_type: ActionType,
        target: str,
        parameters: Optional[Dict[str, Any]] = None,
        description: str = "",
        preconditions: Optional[List[str]] = None,
        postconditions: Optional[List[str]] = None,
        error_recovery: Optional[str] = None,
    ) -> DemonstrationStep:
        """Appends a demonstrated action step to the active session."""
        if demo_id not in self.sessions:
            raise KeyError(f"Demonstration session '{demo_id}' not found.")
        demo = self.sessions[demo_id]
        if demo.status != "RECORDING":
            raise ValueError(f"Session '{demo_id}' is closed (status: {demo.status}).")

        step = DemonstrationStep(
            step_id=f"step-{len(demo.steps) + 1:02d}",
            action_type=action_type,
            target=target,
            parameters=parameters or {},
            description=description,
            preconditions=preconditions or [],
            postconditions=postconditions or [],
            error_recovery=error_recovery,
        )
        demo.steps.append(step)
        return step

    def finish_session(self, demo_id: str) -> CapturedDemonstration:
        """Finalizes the recording session."""
        if demo_id not in self.sessions:
            raise KeyError(f"Demonstration session '{demo_id}' not found.")
        demo = self.sessions[demo_id]
        demo.status = "CAPTURED"
        return demo

    def get_session(self, demo_id: str) -> Optional[CapturedDemonstration]:
        """Retrieves a demonstration session by ID."""
        return self.sessions.get(demo_id)


class DemonstrationAnalyzer:
    """Extracts generalized variables, parameters, and invariants from raw human demonstrations."""

    # Common path and artifact regexes
    PATH_PATTERN = re.compile(r"(/[a-zA-Z0-9_\-\.]+)+|([a-zA-Z]:\\[a-zA-Z0-9_\-\.\\]+)")
    VERSION_PATTERN = re.compile(r"\bv?\d+\.\d+(\.\d+)?(-[a-zA-Z0-9_\-\.]+)?\b")

    def extract_parameter_variables(self, demo: CapturedDemonstration) -> Dict[str, Dict[str, Any]]:
        """Identifies hardcoded literals and abstracts them into parameter templates."""
        extracted_variables: Dict[str, Dict[str, Any]] = {}

        # 1. Extract parameters from step.parameters dicts
        for step in demo.steps:
            for p_name, p_val in step.parameters.items():
                if p_name not in extracted_variables and isinstance(p_val, (str, int, float, bool)):
                    extracted_variables[p_name] = {
                        "name": p_name,
                        "param_type": type(p_val).__name__,
                        "default": p_val,
                        "description": f"Step parameter '{p_name}' from {step.step_id}",
                        "required": True if p_name in ["project", "service", "app", "target_branch", "version", "config_file"] else False,
                    }

        # 2. Check target for pre-templated variables like {{config_file}}
        for step in demo.steps:
            for match in re.findall(r"\{\{([a-zA-Z0-9_]+)\}\}", step.target):
                if match not in extracted_variables:
                    extracted_variables[match] = {
                        "name": match,
                        "param_type": "string",
                        "default": step.parameters.get(match, ""),
                        "description": f"Templated variable '{match}' from target",
                        "required": True,
                    }

        # 3. If target has a path and no template was present, extract target_path if not already parameterized
        for step in demo.steps:
            if "{{" not in step.target and self.PATH_PATTERN.search(step.target):
                # Check if any existing parameter already covers part of target
                covered = any(str(p["default"]) in step.target for p in extracted_variables.values() if p["default"])
                if not covered and "target_path" not in extracted_variables:
                    extracted_variables["target_path"] = {
                        "name": "target_path",
                        "param_type": "filepath",
                        "default": step.target,
                        "description": f"Target file or path for {step.action_type.value}",
                        "required": True,
                    }

        return extracted_variables

    def infer_required_tools(self, demo: CapturedDemonstration) -> List[str]:
        """Infers required tool interfaces from action types."""
        tools: Set[str] = set()
        for step in demo.steps:
            if step.action_type == ActionType.SHELL_COMMAND:
                tools.add("RunTerminalCommandTool")
            elif step.action_type == ActionType.FILE_EDIT:
                tools.add("WriteFileTool")
                tools.add("ReadFileTool")
            elif step.action_type == ActionType.GIT_OPERATION:
                tools.add("GitCommitTool")
                tools.add("GitBranchTool")
            elif step.action_type == ActionType.UI_ACTION:
                tools.add("DesktopGUITool")
            elif step.action_type == ActionType.API_CALL:
                tools.add("BrowserTool")
            elif step.action_type == ActionType.VERIFICATION_STEP:
                tools.add("BaseVerifier")
        return sorted(list(tools))

    def infer_invariants(self, demo: CapturedDemonstration) -> Dict[str, Any]:
        """Synthesizes preconditions and postconditions across the demonstration."""
        all_preconditions: List[str] = []
        all_postconditions: List[str] = []

        for step in demo.steps:
            all_preconditions.extend(step.preconditions)
            all_postconditions.extend(step.postconditions)

        # Deduplicate while preserving order
        dedup_pre = list(dict.fromkeys(all_preconditions))
        dedup_post = list(dict.fromkeys(all_postconditions))

        return {
            "preconditions": dedup_pre if dedup_pre else ["environment_ready == True"],
            "validation_criteria": dedup_post if dedup_post else ["all_steps_exit_code == 0"],
            "tool_dependencies": self.infer_required_tools(demo),
        }


class SkillCompiler:
    """Compiles captured human demonstrations into declarative, reusable executable skills."""

    def __init__(self, analyzer: Optional[DemonstrationAnalyzer] = None) -> None:
        self.analyzer = analyzer or DemonstrationAnalyzer()

    def compile_skill(
        self,
        demo: CapturedDemonstration,
        skill_name: Optional[str] = None,
        version: str = "1.0.0",
    ) -> Dict[str, Any]:
        """Compiles a captured demonstration into an executable skill specification."""
        # 1. Sanitize skill name
        s_name = skill_name or demo.title.lower().replace(" ", "_").replace("-", "_")
        s_name = re.sub(r"[^a-zA-Z0-9_]", "", s_name)

        # 2. Extract parameters and invariants
        parameters = self.analyzer.extract_parameter_variables(demo)
        invariants = self.analyzer.infer_invariants(demo)

        # 3. Formulate procedural instructions and workflow DAG
        instructions_lines: List[str] = [
            f"Skill '{s_name}' extracted from human demonstration by {demo.author}.",
            f"Primary Goal: {demo.goal}",
            "",
            "Execution Workflow:",
        ]

        workflow_dag: List[Dict[str, Any]] = []

        for idx, step in enumerate(demo.steps, start=1):
            target_expr = step.target
            # Replace literal parameter values with template variables
            for p_name, p_meta in parameters.items():
                def_val = str(p_meta.get("default", ""))
                if def_val and def_val in target_expr:
                    target_expr = target_expr.replace(def_val, f"{{{{{p_name}}}}}")

            step_desc = step.description or f"Execute {step.action_type.value} on {step.target}"
            instructions_lines.append(f"{idx}. [{step.action_type.value}] {step_desc} (Command/Target: {step.target})")

            # Template preconditions with extracted parameters
            templated_preconditions = []
            for pre in step.preconditions:
                pre_expr = pre
                for p_name, p_meta in parameters.items():
                    def_val = str(p_meta.get("default", ""))
                    if def_val and def_val in pre_expr:
                        pre_expr = pre_expr.replace(def_val, f"{{{{{p_name}}}}}")
                templated_preconditions.append(pre_expr)

            dag_node = {
                "step_id": step.step_id,
                "sequence": idx,
                "action_type": step.action_type.value,
                "target_template": target_expr,
                "parameters": step.parameters,
                "preconditions": templated_preconditions,
                "postconditions": step.postconditions,
                "error_recovery": step.error_recovery or "HALT_ON_FAILURE",
            }
            workflow_dag.append(dag_node)

        instructions = "\n".join(instructions_lines)

        compiled_spec = {
            "name": s_name,
            "version": version,
            "description": f"Automated skill compiled from demonstration: '{demo.title}'. Goal: {demo.goal}",
            "domain": demo.domain,
            "author": demo.author,
            "source_demo_id": demo.demo_id,
            "required_tools": invariants["tool_dependencies"],
            "parameters": list(parameters.values()),
            "preconditions": invariants["preconditions"],
            "validation_criteria": invariants["validation_criteria"],
            "instructions": instructions,
            "workflow_dag": workflow_dag,
            "metadata": {
                "compiled_at": time.time(),
                "step_count": len(demo.steps),
                "original_environment": demo.captured_environment,
            },
        }

        demo.status = "COMPILED"
        return compiled_spec


class SkillReplayEngine:
    """Executes or simulates a compiled skill against real or sandbox environments."""

    def replay_skill(
        self,
        compiled_skill: Dict[str, Any],
        runtime_params: Optional[Dict[str, Any]] = None,
        dry_run: bool = False,
        simulated_env: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Replays the compiled workflow DAG with runtime parameter injection."""
        params = runtime_params or {}
        env = simulated_env or {}
        start_time = time.perf_counter()

        trace: List[Dict[str, Any]] = []
        workflow = compiled_skill.get("workflow_dag", [])
        success = True
        failed_step = None

        # Check skill parameters
        declared_params = compiled_skill.get("parameters", [])
        for dp in declared_params:
            p_name = dp["name"]
            if dp.get("required", False) and p_name not in params and "default" not in dp:
                return {
                    "success": False,
                    "error": f"Missing required parameter '{p_name}'.",
                    "executed_steps": 0,
                    "trace": [],
                }
            if p_name not in params and "default" in dp:
                params[p_name] = dp["default"]

        # Step-by-step execution simulation
        for step in workflow:
            step_id = step["step_id"]
            action = step["action_type"]
            target_template = step["target_template"]

            # Perform parameter substitution
            resolved_target = target_template
            for k, v in params.items():
                resolved_target = resolved_target.replace(f"{{{{{k}}}}}", str(v))

            # Simulate action execution
            step_trace = {
                "step_id": step_id,
                "action": action,
                "resolved_target": resolved_target,
                "dry_run": dry_run,
                "status": "COMPLETED",
                "preconditions_verified": True,
                "postconditions_met": True,
            }

            # Precondition validation
            for pre in step.get("preconditions", []):
                resolved_pre = pre
                for k, v in params.items():
                    resolved_pre = resolved_pre.replace(f"{{{{{k}}}}}", str(v))

                if resolved_pre.startswith("file_exists:"):
                    fname = resolved_pre.split(":", 1)[1]
                    if env.get("files") is not None and fname not in env.get("files", []):
                        step_trace["preconditions_verified"] = False
                        step_trace["status"] = "FAILED"
                        success = False
                        failed_step = step_id
                        step_trace["error"] = f"Precondition failed: {resolved_pre}"
                        break

            if not step_trace["preconditions_verified"]:
                trace.append(step_trace)
                break

            trace.append(step_trace)

        elapsed_ms = round((time.perf_counter() - start_time) * 1000.0, 2)
        return {
            "skill_name": compiled_skill.get("name"),
            "success": success,
            "dry_run": dry_run,
            "executed_steps": len(trace),
            "total_steps": len(workflow),
            "failed_step": failed_step,
            "applied_parameters": params,
            "postconditions_met": success,
            "execution_time_ms": elapsed_ms,
            "trace": trace,
        }
