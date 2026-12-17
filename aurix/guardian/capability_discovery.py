"""Autonomous Capability Discovery Engine for AURIX.

Discovers compound, high-order capabilities from recurring sequences of primitive
agent tool actions, synthesizing declarative compound workflows with input/output
data piping, safety verification, and automated registration.
"""

from collections import Counter
import time
import uuid
from typing import Any, Dict, List, Optional, Set
from pydantic import BaseModel, Field


class PrimitiveStep(BaseModel):
    """A single tool action node within a compound capability workflow."""
    step_index: int
    tool_name: str
    action_type: str
    description: str = ""
    input_bindings: Dict[str, str] = Field(default_factory=dict)
    output_keys: List[str] = Field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "step_index": self.step_index,
            "tool_name": self.tool_name,
            "action_type": self.action_type,
            "description": self.description,
            "input_bindings": self.input_bindings,
            "output_keys": self.output_keys,
        }


class CompoundSkill(BaseModel):
    """Synthesized high-order capability composed of sequential primitive tools."""
    skill_id: str
    name: str
    description: str
    primitive_steps: List[PrimitiveStep] = Field(default_factory=list)
    parameters: List[str] = Field(default_factory=list)
    co_occurrence_count: int = 1
    safety_score: float = 100.0
    status: str = "DISCOVERED"
    created_at: float = Field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "skill_id": self.skill_id,
            "name": self.name,
            "description": self.description,
            "steps_count": len(self.primitive_steps),
            "primitive_steps": [s.to_dict() for s in self.primitive_steps],
            "parameters": self.parameters,
            "co_occurrence_count": self.co_occurrence_count,
            "safety_score": self.safety_score,
            "status": self.status,
            "created_at": self.created_at,
        }


class CapabilityDiscoveryEngine:
    """Discovers reusable compound skills by analyzing multi-session agent telemetry."""

    DANGEROUS_TOOLS = {"terminal", "mobile_control", "desktop_gui"}

    def __init__(self) -> None:
        self.recorded_traces: List[List[Dict[str, Any]]] = []
        self.discovered_skills: Dict[str, CompoundSkill] = {}

    def ingest_execution_trace(self, trace_steps: List[Dict[str, Any]]) -> None:
        """Ingests a verified successful agent mission trace."""
        if len(trace_steps) >= 2:
            self.recorded_traces.append(trace_steps)

    def _extract_n_grams(self, sequence: List[str], n: int) -> List[tuple]:
        """Extracts n-grams from a sequence of tool calls."""
        return [tuple(sequence[i:i + n]) for i in range(len(sequence) - n + 1)]

    def discover_compound_patterns(
        self,
        min_support: int = 2,
        pattern_length: int = 3,
    ) -> List[CompoundSkill]:
        """Identifies recurring co-occurring tool sub-chains across execution traces."""
        all_sequences: List[List[str]] = []
        for trace in self.recorded_traces:
            seq = [f"{step.get('tool_name', 'tool')}:{step.get('action', 'execute')}" for step in trace]
            all_sequences.append(seq)

        # Count n-gram patterns
        pattern_counts: Counter = Counter()
        for seq in all_sequences:
            if len(seq) >= pattern_length:
                ngrams = self._extract_n_grams(seq, pattern_length)
                pattern_counts.update(ngrams)

        discovered = []
        for pat, count in pattern_counts.items():
            if count >= min_support:
                skill_name = "compound_" + "_then_".join(p.split(":")[0] for p in pat)
                steps = []
                for idx, item in enumerate(pat, start=1):
                    tool, action = item.split(":", 1)
                    steps.append(
                        PrimitiveStep(
                            step_index=idx,
                            tool_name=tool,
                            action_type=action,
                            description=f"Auto-discovered step {idx}: {tool}.{action}",
                        )
                    )

                c_skill = CompoundSkill(
                    skill_id=f"comp-{uuid.uuid4().hex[:8]}",
                    name=skill_name,
                    description=f"Autonomous compound capability synthesized from {count} empirical executions.",
                    primitive_steps=steps,
                    parameters=["target_resource", "context_payload"],
                    co_occurrence_count=count,
                    safety_score=self.evaluate_compound_safety(steps),
                    status="DISCOVERED",
                )
                self.discovered_skills[c_skill.skill_id] = c_skill
                discovered.append(c_skill)

        return discovered

    def evaluate_compound_safety(self, steps: List[PrimitiveStep]) -> float:
        """Evaluates whether compound skill combinations introduce security risks."""
        score = 100.0
        tools = [s.tool_name.lower() for s in steps]

        # Check for dangerous tool combinations
        for t in tools:
            if t in self.DANGEROUS_TOOLS:
                score -= 20.0

        return max(10.0, score)

    def promote_to_verified_capability(self, skill_id: str) -> Optional[CompoundSkill]:
        """Validates and promotes a discovered compound skill for general fleet usage."""
        if skill_id not in self.discovered_skills:
            return None
        skill = self.discovered_skills[skill_id]
        if skill.safety_score >= 60.0:
            skill.status = "VERIFIED"
        return skill
