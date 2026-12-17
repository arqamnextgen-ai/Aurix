"""Aurix Milestone 13 Demo: AI Organization & Department Hierarchy.

Demonstrates:
1. Virtual AI organizational departments with role hierarchies & team memory
2. Enterprise cross-department initiatives (Product -> Engineering -> QA -> SecOps)
3. Multi-department approval sign-offs and status lifecycles
4. Hierarchical escalation chains to Executive leadership
5. UniversalToolGateway governed execution boundary
"""

import sys
import os
import json

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.organization.department import (
    Department,
    DepartmentMember,
    DepartmentType,
    DepartmentRole,
)
from aurix.organization.delegation_protocol import (
    RequestPriority,
    RequestStatus,
)
from aurix.organization.organization_brain import OrganizationBrain
from aurix.tools.organization_tool import OrganizationTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def main():
    print("=" * 80)
    print(" AURIX M13: AI ORGANIZATION & DEPARTMENT HIERARCHY DEMO")
    print("=" * 80)

    # 1. Initialize Corporate Organization Brain
    print("\n[Step 1] Initializing AI Enterprise Organization Brain & Departments...")
    brain = OrganizationBrain(org_name="AURIX Autonomous Enterprise Corp")

    # Construct Virtual Departments
    dept_prod = Department("dept-prod", "Product Management", DepartmentType.PRODUCT_MANAGEMENT, "Roadmap and specifications")
    dept_eng = Department("dept-eng", "Software Engineering", DepartmentType.ENGINEERING, "Core platform architecture & code generation")
    dept_qa = Department("dept-qa", "Quality Assurance", DepartmentType.QUALITY_ASSURANCE, "Regression test suites & verification")
    dept_sec = Department("dept-sec", "Security & SecOps", DepartmentType.SECURITY_SECOPS, "Threat modeling, firewall, & pen-testing")
    dept_exec = Department("dept-exec", "Executive Governance", DepartmentType.EXECUTIVE, "Final sign-offs & strategic escalation")

    brain.register_department(dept_prod)
    brain.register_department(dept_eng)
    brain.register_department(dept_qa)
    brain.register_department(dept_sec)
    brain.register_department(dept_exec)

    # Staff Departments
    dept_prod.add_member(DepartmentMember("m-cpo", "Chief Product Officer Agent", "dept-prod", DepartmentRole.VP_HEAD, "ag-prod-01"))
    dept_eng.add_member(DepartmentMember("m-vp-eng", "VP Engineering Agent", "dept-eng", DepartmentRole.VP_HEAD, "ag-eng-01"))
    dept_eng.add_member(DepartmentMember("m-dev-lead", "Principal CodeAgent", "dept-eng", DepartmentRole.LEAD, "ag-eng-02"))
    dept_qa.add_member(DepartmentMember("m-qa-lead", "QA Director Agent", "dept-qa", DepartmentRole.VP_HEAD, "ag-qa-01"))
    dept_sec.add_member(DepartmentMember("m-ciso", "Chief Information Security Officer Agent", "dept-sec", DepartmentRole.VP_HEAD, "ag-sec-01"))
    dept_exec.add_member(DepartmentMember("m-ceo", "Chief Operating Intelligence Agent", "dept-exec", DepartmentRole.VP_HEAD, "ag-exec-01"))

    # Populate Team Memory & SOPs
    dept_sec.write_memory("deployment_gate_sop", "Mandatory zero-trust scan: zero high/critical CVEs allowed.")
    dept_eng.write_memory("coding_standard", "Strict type hinting, 100% test suite pass, Google style docstrings.")
    brain.set_global_policy("corporate_mission", "Empower human developers with verified, self-governing intelligence.")

    hierarchy = brain.get_organization_hierarchy()
    print(f" -> Organization: {hierarchy['organization_name']}")
    print(f" -> Active Departments: {hierarchy['total_departments']} | Total Autonomous Staff: {hierarchy['total_agents']}")
    for d in hierarchy["departments"]:
        head = d["head_member_id"] or "Unassigned"
        print(f"    * [{d['dept_type']:<20}] {d['name']:<25} (Head: {head}, Members: {d['total_members']})")

    # 2. Inter-Department Delegation & Multi-Signoff Workflow
    print("\n[Step 2] Executing Enterprise Initiative: Feature Release PR-1048...")
    print(" -> Engineering submits validation request requiring QA and SecOps approvals...")

    req = brain.router.submit_request(
        from_dept_id="dept-eng",
        to_dept_id="dept-qa",
        title="Release Gate Validation for Auth Token Cryptographic Upgrade",
        payload={"pr_id": "PR-1048", "component": "aurix.security.vault", "risk_level": "MEDIUM"},
        priority=RequestPriority.HIGH,
        required_signoffs=["dept-qa", "dept-sec"],
    )

    print(f" -> Request ID: {req.request_id} | Status: {req.status.value}")
    print(f" -> Required Department Sign-offs: {req.required_signoffs}")

    # QA Review & Sign-Off
    print("\n -> [Phase 2A] QA Department evaluates regression tests...")
    brain.router.resolve_request(
        request_id=req.request_id,
        approver_id="m-qa-lead",
        dept_id="dept-qa",
        resolution_notes="QA passed: 133/133 tests passed with 100% branch coverage.",
    )
    print(f"    QA Sign-Off Recorded. Collected: {list(req.collected_signoffs.keys())} | Status: {req.status.value}")

    # SecOps Review & Sign-Off
    print("\n -> [Phase 2B] SecOps Department conducts security analysis...")
    brain.router.resolve_request(
        request_id=req.request_id,
        approver_id="m-ciso",
        dept_id="dept-sec",
        resolution_notes="SecOps passed: Firewall invariants confirmed, zero secrets leaked.",
    )
    print(f"    SecOps Sign-Off Recorded. Collected: {list(req.collected_signoffs.keys())} | Status: {req.status.value}")
    print(f" -> All Sign-offs Complete! Request Lifecycle Status: {req.status.value}")

    # 3. Hierarchical Escalation Chain
    print("\n[Step 3] Demonstrating Hierarchical Escalation Chain...")
    stalled_req = brain.router.submit_request(
        from_dept_id="dept-prod",
        to_dept_id="dept-eng",
        title="Conflicting Database Engine Migration",
        payload={"proposal": "Switch SQLite to CockroachDB"},
        priority=RequestPriority.NORMAL,
    )
    print(f" -> Created Request: '{stalled_req.title}' (Status: {stalled_req.status.value})")

    print(" -> Engineering & Product deadlocked on architectural complexity. Escalating...")
    escalated = brain.router.escalate_request(
        request_id=stalled_req.request_id,
        reason="Architectural deadlock between Product velocity and Engineering reliability",
        executive_dept_id="dept-exec",
    )
    print(f" -> Escalation Complete: Status={escalated.status.value}, Priority={escalated.priority.value}")
    print(f" -> Routed To: {escalated.to_dept_id} (Assigned to Head: {escalated.assigned_member_id})")

    # 4. Universal Tool Gateway Governed Invocation
    print("\n[Step 4] Universal Tool Gateway Governed Execution...")
    gateway = UniversalToolGateway()
    org_tool = OrganizationTool(brain=brain)
    gateway.register_tool(org_tool)

    query_req = ToolRequest(
        tool_name="organization",
        arguments={"action": "READ_MEMORY", "department_id": "dept-sec", "memory_key": "deployment_gate_sop"},
    )
    tool_res = gateway.execute_request(query_req)
    print(f" -> Tool Gateway Execution: Success={tool_res.success}, Time={tool_res.execution_time_ms}ms")
    print(f" -> Retrieved SecOps SOP: '{tool_res.output['value']}'")

    print("\n" + "=" * 80)
    print(" AURIX M13 AI ORGANIZATION & HIERARCHY DEMO COMPLETED!")
    print("=" * 80)


if __name__ == "__main__":
    main()
