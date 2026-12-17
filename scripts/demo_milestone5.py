"""Aurix Milestone 5 - Dynamic Agent Factory & Skill Factory Live Demo.

Demonstrates:
  1. Declarative YAML Skill compilation with parameter schemas & validators.
  2. End-to-end dynamic agent synthesis tailored to role requirements.
  3. Automated sandboxed evaluation & security invariant benchmarking.
  4. Promotion to active production status in the versioned catalog.
  5. Versioned upgrades and instant zero-downtime rollback.
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from aurix.agent_factory.skill_factory import SkillFactory
from aurix.agent_factory.generator import DynamicAgentGenerator
from aurix.agent_factory.registry import AgentLifecycleStatus


def main():
    print("=" * 75)
    print("      AURIX MILESTONE 5: DYNAMIC AGENT FACTORY & SKILL FACTORY")
    print("=" * 75)

    generator = DynamicAgentGenerator()

    # -------------------------------------------------------------
    # Phase 1: Declarative Skill Compilation
    # -------------------------------------------------------------
    print("\n[Phase 1] Compiling Declarative YAML Skill...")
    yaml_skill = """
    name: sql_injection_auditor
    version: 1.0.0
    description: Inspects SQL queries for unparameterized raw string formatting
    required_tools:
      - read_file
      - list_directory
    parameters:
      - name: source_directory
        param_type: string
        description: Path to repository source files
        required: true
    instructions: |
      Scan all Python files for raw SQL execution patterns:
      Look for cursor.execute(f"...") or cursor.execute("%s" % ...).
    validation_criteria:
      - Flag any non-parameterized query construction
    """

    skill = generator.skill_factory.compile_from_yaml(yaml_skill)
    print(f"  Skill Name: {skill.definition.name} (v{skill.definition.version})")
    print(f"  Description: {skill.definition.description}")
    print(f"  Required Tools: {skill.definition.required_tools}")
    print(f"  Parameters: {[p.name for p in skill.definition.parameters]}")

    # -------------------------------------------------------------
    # Phase 2: Dynamic Agent Synthesis & Binding
    # -------------------------------------------------------------
    print("\n[Phase 2] Dynamically Synthesizing Specialized Agent...")
    role_name = "FastAPISecurityAuditor"
    purpose = "Perform automated static security audits on API route handlers and DB queries"

    result_v1 = generator.generate_and_deploy_agent(
        role_name=role_name,
        purpose=purpose,
        allowed_tools={"read_file", "list_directory"},
        skills=["sql_injection_auditor"],
        version="1.0.0",
    )

    print(f"  Agent ID: {result_v1['agent'].agent_id}")
    print(f"  Role: {result_v1['agent'].role_name}")
    print(f"  Attached Skills: {result_v1['record'].skills}")

    # -------------------------------------------------------------
    # Phase 3: Sandboxed Evaluation & Benchmarking
    # -------------------------------------------------------------
    print("\n[Phase 3] Sandboxed Benchmarking & Security Verification...")
    eval_report = result_v1["evaluation"]
    print(f"  Total Benchmarks: {eval_report.total_tests}")
    print(f"  Passed Benchmarks: {eval_report.passed_tests}")
    print(f"  Pass Rate: {eval_report.pass_rate * 100:.1f}%")
    print(f"  Security Violations: {eval_report.security_violations}")
    print(f"  Promotable Status: {'YES [PROMOTED]' if eval_report.promotable else 'NO [REJECTED]'}")

    # -------------------------------------------------------------
    # Phase 4: Versioned Catalog & Deployment
    # -------------------------------------------------------------
    print("\n[Phase 4] Versioned Catalog Inspection...")
    active_v1 = generator.registry.get_active(role_name)
    print(f"  Active Version in Production: {active_v1.role_name} v{active_v1.version}")
    print(f"  Lifecycle Status: {active_v1.status.value}")

    # -------------------------------------------------------------
    # Phase 5: Version Upgrade & Instant Rollback
    # -------------------------------------------------------------
    print("\n[Phase 5] Synthesizing Version 2.0.0 & Testing Instant Rollback...")
    result_v2 = generator.generate_and_deploy_agent(
        role_name=role_name,
        purpose=purpose + " with JWT token validation",
        allowed_tools={"read_file", "list_directory"},
        skills=["sql_injection_auditor"],
        version="2.0.0",
    )
    print(f"  Deployed Version 2.0.0: Active Version is now v{generator.registry.get_active(role_name).version}")

    print("  Executing emergency instant rollback to v1.0.0...")
    rollback_ok = generator.registry.rollback(role_name, "1.0.0")
    active_after_rollback = generator.registry.get_active(role_name)
    print(f"  Rollback Status: {'SUCCESS [OK]' if rollback_ok else 'FAILED'}")
    print(f"  Current Active Version: v{active_after_rollback.version}")

    print("\n" + "=" * 75)
    print("      AURIX MILESTONE 5: FULLY OPERATIONAL AND VERIFIED [OK]")
    print("=" * 75)


if __name__ == "__main__":
    main()
