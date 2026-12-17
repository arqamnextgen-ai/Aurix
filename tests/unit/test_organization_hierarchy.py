"""Unit tests for Aurix AI Organization & Department Hierarchy (Milestone 13).

Validates Department, DepartmentMember, CrossDepartmentRouter,
OrganizationBrain, and OrganizationTool.
"""

import pytest
from aurix.organization.department import (
    Department,
    DepartmentMember,
    DepartmentType,
    DepartmentRole,
)
from aurix.organization.delegation_protocol import (
    CrossDepartmentRouter,
    InterDepartmentRequest,
    RequestPriority,
    RequestStatus,
)
from aurix.organization.organization_brain import OrganizationBrain
from aurix.tools.organization_tool import OrganizationTool


class TestDepartmentAndMembers:
    """Tests for department structures, roles, and departmental team memory."""

    def test_create_dept_and_add_members(self):
        dept = Department(
            department_id="dept-eng",
            name="Engineering Division",
            dept_type=DepartmentType.ENGINEERING,
        )
        head = DepartmentMember(
            member_id="m-vp-eng",
            name="VP of Engineering Agent",
            department_id="dept-eng",
            role=DepartmentRole.VP_HEAD,
            agent_id="ag-eng-01",
        )
        engineer = DepartmentMember(
            member_id="m-dev-01",
            name="Senior Backend CodeAgent",
            department_id="dept-eng",
            role=DepartmentRole.SPECIALIST,
            agent_id="ag-eng-02",
        )
        dept.add_member(head)
        dept.add_member(engineer)

        assert dept.head_member_id == "m-vp-eng"
        assert len(dept.members) == 2
        assert dept.get_member("m-dev-01").role == DepartmentRole.SPECIALIST

    def test_department_team_memory(self):
        dept = Department(
            department_id="dept-qa",
            name="Quality Assurance",
            dept_type=DepartmentType.QUALITY_ASSURANCE,
        )
        dept.write_memory("pr_verification_sop", "Run full pytest suite and verify 0 coverage regression.")
        sop = dept.read_memory("pr_verification_sop")
        assert "Run full pytest" in sop
        assert dept.read_memory("non_existent") is None


class TestCrossDepartmentRouter:
    """Tests for inter-department request delegation, multi-signoffs, and escalations."""

    def test_delegation_and_signoff(self):
        eng = Department("dept-eng", "Engineering", DepartmentType.ENGINEERING)
        sec = Department("dept-sec", "SecOps", DepartmentType.SECURITY_SECOPS)
        sec.set_head("m-ciso")

        departments = {"dept-eng": eng, "dept-sec": sec}
        router = CrossDepartmentRouter(departments=departments)

        req = router.submit_request(
            from_dept_id="dept-eng",
            to_dept_id="dept-sec",
            title="Penetration Audit for OAuth Token Rotation",
            payload={"pr_id": "PR-402"},
            priority=RequestPriority.HIGH,
        )

        assert req.status == RequestStatus.ACCEPTED
        assert req.assigned_member_id == "m-ciso"

        # Resolve with sign-off
        resolved = router.resolve_request(
            request_id=req.request_id,
            approver_id="m-ciso",
            dept_id="dept-sec",
            resolution_notes="Audit passed with zero vulnerabilities detected.",
        )
        assert resolved is not None
        assert resolved.status == RequestStatus.COMPLETED
        assert "dept-sec" in resolved.collected_signoffs

    def test_escalation_to_executive(self):
        eng = Department("dept-eng", "Engineering", DepartmentType.ENGINEERING)
        exec_dept = Department("dept-exec", "Executive Leadership", DepartmentType.EXECUTIVE)
        exec_dept.set_head("m-ceo")

        departments = {"dept-eng": eng, "dept-exec": exec_dept}
        router = CrossDepartmentRouter(departments=departments)

        req = router.submit_request(
            from_dept_id="dept-eng",
            to_dept_id="dept-eng",
            title="Conflicting Architecture Standards",
            payload={"conflict": "REST vs gRPC"},
        )

        escalated = router.escalate_request(
            request_id=req.request_id,
            reason="Deadlock in engineering consensus",
            executive_dept_id="dept-exec",
        )
        assert escalated is not None
        assert escalated.status == RequestStatus.ESCALATED
        assert escalated.priority == RequestPriority.CRITICAL
        assert escalated.to_dept_id == "dept-exec"
        assert escalated.assigned_member_id == "m-ceo"


class TestOrganizationBrain:
    """Tests for enterprise orchestrator and corporate initiatives."""

    def test_enterprise_hierarchy_and_initiatives(self):
        brain = OrganizationBrain(org_name="AURIX Corp")
        prod = Department("dept-prod", "Product", DepartmentType.PRODUCT_MANAGEMENT)
        eng = Department("dept-eng", "Engineering", DepartmentType.ENGINEERING)
        qa = Department("dept-qa", "QA", DepartmentType.QUALITY_ASSURANCE)

        brain.register_department(prod)
        brain.register_department(eng)
        brain.register_department(qa)

        brain.set_global_policy("compliance_standard", "SOC-2 Type II")
        assert brain.get_global_policy("compliance_standard") == "SOC-2 Type II"

        requests = brain.execute_cross_department_initiative(
            initiative_name="v2.0 Enterprise Release",
            initiator_dept_id="dept-prod",
            target_depts=["dept-eng", "dept-qa"],
            task_payload={"release_version": "v2.0.0"},
        )
        assert len(requests) == 2

        hierarchy = brain.get_organization_hierarchy()
        assert hierarchy["organization_name"] == "AURIX Corp"
        assert hierarchy["total_departments"] == 3


class TestOrganizationTool:
    """Tests for OrganizationTool UniversalToolGateway execution."""

    def test_tool_workflow(self):
        tool = OrganizationTool()

        # 1. Create department
        c_res = tool.execute(
            action="CREATE_DEPARTMENT",
            department_id="dept-secops",
            department_name="Security Operations",
            dept_type="SECURITY_SECOPS",
        )
        assert c_res.success is True

        # 2. Add member
        m_res = tool.execute(
            action="ADD_MEMBER",
            department_id="dept-secops",
            member_id="m-sec-lead",
            member_name="SecOps Lead Agent",
            role="VP_HEAD",
        )
        assert m_res.success is True

        # 3. Write memory
        w_res = tool.execute(
            action="WRITE_MEMORY",
            department_id="dept-secops",
            memory_key="threat_model_checklist",
            memory_value=["STRIDE", "OWASP Top 10"],
        )
        assert w_res.success is True

        # 4. Read memory
        r_res = tool.execute(
            action="READ_MEMORY",
            department_id="dept-secops",
            memory_key="threat_model_checklist",
        )
        assert r_res.success is True
        assert "STRIDE" in r_res.output["value"]

        # 5. Get hierarchy
        h_res = tool.execute(action="GET_HIERARCHY")
        assert h_res.success is True
        assert h_res.output["total_departments"] >= 1

    def test_tool_dry_run(self):
        tool = OrganizationTool()
        dry_res = tool.dry_run(action="GET_HIERARCHY")
        assert dry_res.success is True
        assert dry_res.dry_run is True
