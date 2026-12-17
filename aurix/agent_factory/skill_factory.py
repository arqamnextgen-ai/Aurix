"""Skill Factory and YAML/JSON Skill Compiler for Aurix.

Allows defining modular, reusable skills as declarative manifests with parameter
schemas, required tool bindings, execution workflows, and post-execution validators.
"""

import yaml
import json
import logging
from typing import Dict, Any, List, Optional, Callable
from pydantic import BaseModel, Field

from aurix.tools.base import ToolResult

logger = logging.getLogger("aurix.agent_factory.skill_factory")


class SkillParameter(BaseModel):
    """Parameter definition for a skill input."""
    name: str
    param_type: str = "string"
    description: str = ""
    required: bool = True
    default: Optional[Any] = None


class SkillDefinition(BaseModel):
    """Declarative specification of a reusable agent skill."""
    name: str
    version: str = "1.0.0"
    description: str
    required_tools: List[str] = Field(default_factory=list)
    parameters: List[SkillParameter] = Field(default_factory=list)
    instructions: str
    validation_criteria: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ExecutableSkill:
    """Compiled runtime instance of a SkillDefinition bound to an agent."""

    def __init__(self, definition: SkillDefinition) -> None:
        self.definition = definition

    def validate_inputs(self, kwargs: Dict[str, Any]) -> List[str]:
        """Validates input arguments against skill parameters."""
        errors = []
        for param in self.definition.parameters:
            if param.required and param.name not in kwargs and param.default is None:
                errors.append(f"Missing required parameter '{param.name}' for skill '{self.definition.name}'.")
        return errors

    def format_prompt(self, kwargs: Dict[str, Any]) -> str:
        """Injects arguments into skill instructions."""
        prompt = f"Skill: {self.definition.name} (v{self.definition.version})\n{self.definition.description}\n\n"
        prompt += f"Instructions:\n{self.definition.instructions}\n\nInputs:\n"
        for k, v in kwargs.items():
            prompt += f"  - {k}: {v}\n"
        return prompt


class SkillFactory:
    """Compiles and registers declarative skills from YAML or JSON manifests."""

    def __init__(self) -> None:
        self._skills: Dict[str, SkillDefinition] = {}

    def compile_from_yaml(self, yaml_content: str) -> ExecutableSkill:
        """Parses a YAML string into a compiled ExecutableSkill."""
        data = yaml.safe_load(yaml_content)
        skill_def = SkillDefinition(**data)
        self.register_skill(skill_def)
        return ExecutableSkill(skill_def)

    def compile_from_dict(self, data: Dict[str, Any]) -> ExecutableSkill:
        """Parses a dictionary into a compiled ExecutableSkill."""
        skill_def = SkillDefinition(**data)
        self.register_skill(skill_def)
        return ExecutableSkill(skill_def)

    def register_skill(self, definition: SkillDefinition) -> None:
        """Stores a skill definition in the registry."""
        key = f"{definition.name}:{definition.version}"
        self._skills[key] = definition
        # Also map unversioned name to latest
        self._skills[definition.name] = definition
        logger.info("Registered skill '%s' (v%s)", definition.name, definition.version)

    def get_skill(self, name_or_versioned: str) -> Optional[ExecutableSkill]:
        """Retrieves a compiled skill by name or name:version."""
        defn = self._skills.get(name_or_versioned)
        return ExecutableSkill(defn) if defn else None

    def list_skills(self) -> List[Dict[str, Any]]:
        """Returns metadata for all registered unique skills."""
        seen = set()
        result = []
        for key, defn in self._skills.items():
            if ":" in key and defn.name not in seen:
                seen.add(defn.name)
                result.append({
                    "name": defn.name,
                    "version": defn.version,
                    "description": defn.description,
                    "required_tools": defn.required_tools,
                })
        return result
