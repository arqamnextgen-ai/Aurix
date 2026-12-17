"""Organization Brain - High-level AI Enterprise Orchestrator & Intelligence Hub.

Maintains organizational topology, shared company knowledge, cross-department
initiatives, governance policies, semantic knowledge graphs, knowledge expiration
governance, and interactive human expertise capture to executable skills.
"""

from typing import Any, Dict, List, Optional
import uuid

from aurix.organization.department import Department, DepartmentType, DepartmentMember, DepartmentRole
from aurix.organization.delegation_protocol import (
    CrossDepartmentRouter,
    InterDepartmentRequest,
    RequestPriority,
    RequestStatus,
)
from aurix.organization.knowledge_graph import (
    OrganizationKnowledgeGraph,
    KnowledgeNode,
    KnowledgeEdge,
    NodeType,
    EdgeType,
    AccessLevel,
)
from aurix.organization.expiration_engine import (
    KnowledgeExpirationEngine,
    ExpirationPolicy,
    ReverificationRequest,
    StalenessStatus,
)
from aurix.organization.expertise_capture import (
    ExpertiseCaptureRecorder,
    DemonstrationAnalyzer,
    SkillCompiler,
    SkillReplayEngine,
    ActionType,
    CapturedDemonstration,
    DemonstrationStep,
)


class OrganizationBrain:
    """Enterprise-level orchestrator coordinating departments, intelligence index, and expertise capture."""

    def __init__(
        self,
        org_name: str = "AURIX Enterprise Intelligence",
        knowledge_graph: Optional[OrganizationKnowledgeGraph] = None,
        expiration_policy: Optional[ExpirationPolicy] = None,
    ) -> None:
        self.org_name = org_name
        self.departments: Dict[str, Department] = {}
        self.router = CrossDepartmentRouter(departments=self.departments)
        self.global_knowledge: Dict[str, Any] = {}

        # M28 Subsystems:
        self.knowledge_graph = knowledge_graph or OrganizationKnowledgeGraph()
        self.expiration_engine = KnowledgeExpirationEngine(
            graph=self.knowledge_graph,
            policy=expiration_policy,
        )
        self.recorder = ExpertiseCaptureRecorder()
        self.analyzer = DemonstrationAnalyzer()
        self.compiler = SkillCompiler(analyzer=self.analyzer)
        self.replay_engine = SkillReplayEngine()

    # --------------------------------------------------------------------------
    # Department & Enterprise Governance
    # --------------------------------------------------------------------------

    def register_department(self, department: Department) -> Department:
        """Registers a department into the organization."""
        self.departments[department.department_id] = department
        # Also register as node in knowledge graph
        dept_node = KnowledgeNode(
            node_id=department.department_id,
            node_type=NodeType.DEPARTMENT,
            title=department.name,
            content=f"Organizational Department: {department.name} ({department.dept_type.value})",
            department_id=department.department_id,
            access_level=AccessLevel.PUBLIC,
            tags=["department", department.dept_type.value.lower()],
        )
        self.knowledge_graph.add_node(dept_node)
        return department

    def get_department(self, department_id: str) -> Optional[Department]:
        """Retrieves a department by ID."""
        return self.departments.get(department_id)

    def set_global_policy(self, key: str, policy_data: Any) -> None:
        """Sets a corporate-wide governance policy or guideline."""
        self.global_knowledge[key] = policy_data

    def get_global_policy(self, key: str) -> Optional[Any]:
        """Reads a corporate-wide governance policy."""
        return self.global_knowledge.get(key)

    def execute_cross_department_initiative(
        self,
        initiative_name: str,
        initiator_dept_id: str,
        target_depts: List[str],
        task_payload: Dict[str, Any],
        priority: RequestPriority = RequestPriority.HIGH,
    ) -> List[InterDepartmentRequest]:
        """Dispatches an enterprise initiative requiring sign-offs across multiple departments."""
        dispatched_requests = []
        for target_id in target_depts:
            req = self.router.submit_request(
                from_dept_id=initiator_dept_id,
                to_dept_id=target_id,
                title=f"[{initiative_name}] Inter-department task for {target_id}",
                payload=task_payload,
                priority=priority,
                required_signoffs=[target_id],
            )
            dispatched_requests.append(req)
        return dispatched_requests

    def get_organization_hierarchy(self) -> Dict[str, Any]:
        """Returns the full corporate hierarchy and staffing summary."""
        total_staff = sum(len(d.members) for d in self.departments.values())
        return {
            "organization_name": self.org_name,
            "total_departments": len(self.departments),
            "total_agents": total_staff,
            "departments": [d.to_dict() for d in self.departments.values()],
            "active_requests_count": len(self.router.get_requests(status=RequestStatus.PENDING))
            + len(self.router.get_requests(status=RequestStatus.ACCEPTED)),
            "knowledge_nodes_count": len(self.knowledge_graph.nodes),
            "pending_reverifications_count": len(
                [r for r in self.expiration_engine.reverification_queue.values() if r.status == "SCHEDULED"]
            ),
        }

    # --------------------------------------------------------------------------
    # Semantic Intelligence Index & Knowledge Graph
    # --------------------------------------------------------------------------

    def index_knowledge(
        self,
        title: str,
        content: str,
        node_type: NodeType = NodeType.DOCUMENT,
        department_id: Optional[str] = None,
        access_level: AccessLevel = AccessLevel.INTERNAL,
        tags: Optional[List[str]] = None,
        ttl_seconds: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None,
        node_id: Optional[str] = None,
    ) -> KnowledgeNode:
        """Indexes an enterprise document, SOP, codebase, or decision into the organization graph."""
        nid = node_id or f"kn-{uuid.uuid4().hex[:8]}"
        node = KnowledgeNode(
            node_id=nid,
            node_type=node_type,
            title=title,
            content=content,
            department_id=department_id,
            access_level=access_level,
            tags=tags or [],
            ttl_seconds=ttl_seconds,
            metadata=metadata or {},
        )
        self.knowledge_graph.add_node(node)

        # If owned by a department, link OWNED_BY edge
        if department_id and department_id in self.knowledge_graph.nodes:
            self.knowledge_graph.add_edge(
                source_id=nid,
                target_id=department_id,
                edge_type=EdgeType.OWNED_BY,
            )

        return node

    def link_knowledge(
        self,
        source_id: str,
        target_id: str,
        edge_type: EdgeType,
        properties: Optional[Dict[str, Any]] = None,
    ) -> KnowledgeEdge:
        """Connects two enterprise knowledge entities with a semantic relation."""
        return self.knowledge_graph.add_edge(
            source_id=source_id,
            target_id=target_id,
            edge_type=edge_type,
            properties=properties,
        )

    def query_knowledge(
        self,
        query_text: str,
        department_id: Optional[str] = None,
        user_role: Optional[str] = None,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """Queries organizational intelligence with RBAC security and relevance scoring."""
        return self.knowledge_graph.query_semantic(
            query_text=query_text,
            department_id=department_id,
            user_role=user_role,
            limit=limit,
        )

    # --------------------------------------------------------------------------
    # Human Expertise Capture & Skill Synthesis
    # --------------------------------------------------------------------------

    def start_expertise_capture(
        self,
        title: str,
        goal: str,
        author: str = "lead_engineer",
        domain: str = "DevOps",
        demo_id: Optional[str] = None,
        environment: Optional[Dict[str, Any]] = None,
    ) -> CapturedDemonstration:
        """Starts recording a human screen/CLI demonstration session."""
        return self.recorder.start_session(
            title=title,
            goal=goal,
            author=author,
            domain=domain,
            demo_id=demo_id,
            environment=environment,
        )

    def record_demonstration_step(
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
        """Records an action in the demonstration."""
        return self.recorder.record_step(
            demo_id=demo_id,
            action_type=action_type,
            target=target,
            parameters=parameters,
            description=description,
            preconditions=preconditions,
            postconditions=postconditions,
            error_recovery=error_recovery,
        )

    def finish_expertise_capture(self, demo_id: str) -> CapturedDemonstration:
        """Finishes the human demonstration recording."""
        return self.recorder.finish_session(demo_id)

    def compile_demonstration_to_skill(
        self,
        demo_id: str,
        skill_name: Optional[str] = None,
        version: str = "1.0.0",
        register_in_knowledge_graph: bool = True,
    ) -> Dict[str, Any]:
        """Analyzes a recorded demonstration and compiles it into an executable skill."""
        demo = self.recorder.get_session(demo_id)
        if not demo:
            raise KeyError(f"Demonstration '{demo_id}' not found.")
        if demo.status == "RECORDING":
            demo = self.recorder.finish_session(demo_id)

        compiled_skill = self.compiler.compile_skill(demo=demo, skill_name=skill_name, version=version)

        # Register synthesized skill as an organization knowledge asset
        if register_in_knowledge_graph:
            self.index_knowledge(
                title=f"Synthesized Skill: {compiled_skill['name']}",
                content=compiled_skill["instructions"],
                node_type=NodeType.SKILL,
                tags=["skill", compiled_skill.get("domain", "").lower(), "synthesized"],
                metadata={"source_demo_id": demo_id, "version": version},
            )

        return compiled_skill

    def replay_skill(
        self,
        compiled_skill: Dict[str, Any],
        runtime_params: Optional[Dict[str, Any]] = None,
        dry_run: bool = False,
        simulated_env: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Executes or dry-runs a compiled skill with parameter injection."""
        return self.replay_engine.replay_skill(
            compiled_skill=compiled_skill,
            runtime_params=runtime_params,
            dry_run=dry_run,
            simulated_env=simulated_env,
        )

    # --------------------------------------------------------------------------
    # Knowledge Expiration & Staleness Governance
    # --------------------------------------------------------------------------

    def run_staleness_audit(self, current_time: Optional[float] = None) -> Dict[str, Any]:
        """Audits the enterprise knowledge graph and auto-schedules re-verification."""
        return self.expiration_engine.scan_all_staleness(current_time=current_time)

    def handle_code_change_invalidation(
        self,
        affected_entity_id: str,
        commit_hash: str = "head",
        reason: str = "Codebase updated via Git commit",
    ) -> List[str]:
        """Cascades invalidation to all docs and SOPs depending on changed code/service."""
        return self.expiration_engine.handle_event_invalidation(
            event_type="GIT_COMMIT",
            affected_entity_id=affected_entity_id,
            reason=f"{reason} (commit {commit_hash})",
        )

    def verify_and_refresh_knowledge(
        self,
        node_id: str,
        verifier_id: str,
        new_content: Optional[str] = None,
    ) -> KnowledgeNode:
        """Confirms knowledge accuracy, resets staleness scores, and closes work tickets."""
        return self.expiration_engine.verify_and_refresh_node(
            node_id=node_id,
            verifier_id=verifier_id,
            new_content=new_content,
        )
