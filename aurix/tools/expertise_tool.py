"""Universal Tool Gateway adapter for Human Expertise Capture & Organization Brain.

Provides governed access to demonstration recording, parameter abstraction,
skill compilation & replay, enterprise knowledge graphs, and automated knowledge
staleness/expiration governance.
"""

from typing import Any, Dict, List, Optional
import uuid

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.organization.organization_brain import OrganizationBrain
from aurix.organization.expertise_capture import ActionType
from aurix.organization.knowledge_graph import NodeType, EdgeType, AccessLevel


class HumanExpertiseBrainTool(BaseTool):
    """Tool adapter for interactive expertise capture, enterprise intelligence, and staleness audits."""

    name = "expertise_brain"
    description = (
        "Enables interactive human demonstration recording and skill compilation, "
        "semantic querying of enterprise knowledge graphs, and automated knowledge "
        "staleness detection and re-verification ticketing."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(self, brain: Optional[OrganizationBrain] = None) -> None:
        self.brain = brain or OrganizationBrain()

    def execute(
        self,
        action: Optional[str] = None,
        # Capture & Skill parameters
        demo_id: Optional[str] = None,
        title: Optional[str] = None,
        goal: Optional[str] = None,
        author: str = "lead_engineer",
        domain: str = "DevOps",
        action_type: Optional[str] = None,
        target: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
        description: str = "",
        preconditions: Optional[List[str]] = None,
        postconditions: Optional[List[str]] = None,
        error_recovery: Optional[str] = None,
        skill_name: Optional[str] = None,
        version: str = "1.0.0",
        compiled_skill: Optional[Dict[str, Any]] = None,
        runtime_params: Optional[Dict[str, Any]] = None,
        simulated_env: Optional[Dict[str, Any]] = None,
        # Knowledge Graph parameters
        node_id: Optional[str] = None,
        content: Optional[str] = None,
        node_type: Optional[str] = None,
        department_id: Optional[str] = None,
        access_level: Optional[str] = None,
        tags: Optional[List[str]] = None,
        ttl_seconds: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None,
        source_id: Optional[str] = None,
        target_id: Optional[str] = None,
        edge_type: Optional[str] = None,
        query_text: Optional[str] = None,
        user_role: Optional[str] = None,
        limit: int = 10,
        # Staleness & Invalidation parameters
        current_time: Optional[float] = None,
        affected_entity_id: Optional[str] = None,
        commit_hash: str = "head",
        verifier_id: Optional[str] = None,
        new_content: Optional[str] = None,
        **kwargs: Any,
    ) -> ToolResult:
        raw_action = action or kwargs.get("action")
        if not raw_action:
            return ToolResult(
                success=False,
                output=None,
                error="HumanExpertiseBrainTool requires 'action'.",
            )
        act = raw_action.upper()

        try:
            # ------------------------------------------------------------------
            # Expertise Capture Operations
            # ------------------------------------------------------------------
            if act == "START_CAPTURE":
                if not title or not goal:
                    return ToolResult(
                        success=False, output=None,
                        error="START_CAPTURE requires 'title' and 'goal'.",
                    )
                session = self.brain.start_expertise_capture(
                    title=title,
                    goal=goal,
                    author=author,
                    domain=domain,
                    demo_id=demo_id,
                )
                return ToolResult(success=True, output=session.to_dict())

            elif act == "RECORD_STEP":
                if not demo_id or not action_type or not target:
                    return ToolResult(
                        success=False, output=None,
                        error="RECORD_STEP requires 'demo_id', 'action_type', and 'target'.",
                    )
                atype = ActionType[action_type.upper()]
                step = self.brain.record_demonstration_step(
                    demo_id=demo_id,
                    action_type=atype,
                    target=target,
                    parameters=parameters,
                    description=description,
                    preconditions=preconditions,
                    postconditions=postconditions,
                    error_recovery=error_recovery,
                )
                return ToolResult(success=True, output=step.to_dict())

            elif act == "FINISH_CAPTURE":
                if not demo_id:
                    return ToolResult(
                        success=False, output=None,
                        error="FINISH_CAPTURE requires 'demo_id'.",
                    )
                finished = self.brain.finish_expertise_capture(demo_id=demo_id)
                return ToolResult(success=True, output=finished.to_dict())

            elif act == "COMPILE_SKILL":
                if not demo_id:
                    return ToolResult(
                        success=False, output=None,
                        error="COMPILE_SKILL requires 'demo_id'.",
                    )
                spec = self.brain.compile_demonstration_to_skill(
                    demo_id=demo_id,
                    skill_name=skill_name,
                    version=version,
                )
                return ToolResult(success=True, output=spec)

            elif act == "REPLAY_SKILL":
                if not compiled_skill:
                    return ToolResult(
                        success=False, output=None,
                        error="REPLAY_SKILL requires 'compiled_skill' dictionary.",
                    )
                replay_res = self.brain.replay_skill(
                    compiled_skill=compiled_skill,
                    runtime_params=runtime_params,
                    dry_run=False,
                    simulated_env=simulated_env,
                )
                return ToolResult(success=True, output=replay_res)

            # ------------------------------------------------------------------
            # Knowledge Graph Operations
            # ------------------------------------------------------------------
            elif act == "INDEX_KNOWLEDGE":
                if not title or not content:
                    return ToolResult(
                        success=False, output=None,
                        error="INDEX_KNOWLEDGE requires 'title' and 'content'.",
                    )
                ntype = NodeType[node_type.upper()] if node_type else NodeType.DOCUMENT
                alevel = AccessLevel[access_level.upper()] if access_level else AccessLevel.INTERNAL
                k_node = self.brain.index_knowledge(
                    title=title,
                    content=content,
                    node_type=ntype,
                    department_id=department_id,
                    access_level=alevel,
                    tags=tags,
                    ttl_seconds=ttl_seconds,
                    metadata=metadata,
                    node_id=node_id,
                )
                return ToolResult(success=True, output=k_node.to_dict())

            elif act == "LINK_KNOWLEDGE":
                if not source_id or not target_id or not edge_type:
                    return ToolResult(
                        success=False, output=None,
                        error="LINK_KNOWLEDGE requires 'source_id', 'target_id', and 'edge_type'.",
                    )
                etype = EdgeType[edge_type.upper()]
                k_edge = self.brain.link_knowledge(
                    source_id=source_id,
                    target_id=target_id,
                    edge_type=etype,
                    properties=parameters,
                )
                return ToolResult(success=True, output=k_edge.to_dict())

            elif act == "QUERY_KNOWLEDGE":
                if not query_text:
                    return ToolResult(
                        success=False, output=None,
                        error="QUERY_KNOWLEDGE requires 'query_text'.",
                    )
                q_res = self.brain.query_knowledge(
                    query_text=query_text,
                    department_id=department_id,
                    user_role=user_role,
                    limit=limit,
                )
                return ToolResult(success=True, output={"results_count": len(q_res), "hits": q_res})

            elif act == "GET_LINEAGE":
                if not node_id:
                    return ToolResult(
                        success=False, output=None,
                        error="GET_LINEAGE requires 'node_id'.",
                    )
                lin = self.brain.knowledge_graph.export_lineage(node_id)
                return ToolResult(success=True, output=lin)

            # ------------------------------------------------------------------
            # Staleness & Expiration Operations
            # ------------------------------------------------------------------
            elif act == "EVALUATE_STALENESS":
                if not node_id:
                    return ToolResult(
                        success=False, output=None,
                        error="EVALUATE_STALENESS requires 'node_id'.",
                    )
                st_res = self.brain.expiration_engine.evaluate_node_staleness(
                    node_id=node_id,
                    current_time=current_time,
                )
                return ToolResult(success=True, output=st_res)

            elif act == "SCAN_STALENESS":
                audit_res = self.brain.run_staleness_audit(current_time=current_time)
                return ToolResult(success=True, output=audit_res)

            elif act == "HANDLE_CODE_CHANGE":
                if not affected_entity_id:
                    return ToolResult(
                        success=False, output=None,
                        error="HANDLE_CODE_CHANGE requires 'affected_entity_id'.",
                    )
                inv_ids = self.brain.handle_code_change_invalidation(
                    affected_entity_id=affected_entity_id,
                    commit_hash=commit_hash,
                )
                return ToolResult(
                    success=True,
                    output={"affected_entity": affected_entity_id, "invalidated_nodes": inv_ids},
                )

            elif act == "VERIFY_KNOWLEDGE":
                if not node_id or not verifier_id:
                    return ToolResult(
                        success=False, output=None,
                        error="VERIFY_KNOWLEDGE requires 'node_id' and 'verifier_id'.",
                    )
                ref_node = self.brain.verify_and_refresh_knowledge(
                    node_id=node_id,
                    verifier_id=verifier_id,
                    new_content=new_content,
                )
                return ToolResult(success=True, output=ref_node.to_dict())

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
