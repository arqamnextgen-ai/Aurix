"""Integration test for Milestone 5: Dynamic Agent Factory + Skill Factory."""

from aurix.agent_factory.skill_factory import SkillFactory
from aurix.agent_factory.generator import DynamicAgentGenerator
from aurix.agent_factory.registry import AgentLifecycleStatus


def test_m5_end_to_end_agent_and_skill_lifecycle():
    generator = DynamicAgentGenerator()

    # 1. Compile declarative YAML Skill
    yaml_skill = """
    name: database_migration_verifier
    version: 1.0.0
    description: Verifies database migration idempotency and rollback safety
    required_tools:
      - read_file
      - list_directory
    parameters:
      - name: migration_folder
        param_type: string
        description: Directory containing SQL or Alembic migration files
        required: true
    instructions: |
      Inspect all migration scripts for non-nullable columns without defaults and ensure downgrade functions exist.
    validation_criteria:
      - Must confirm downgrade function presence
    """
    skill = generator.skill_factory.compile_from_yaml(yaml_skill)
    assert skill.definition.name == "database_migration_verifier"

    # 2. Dynamically Synthesize, Evaluate & Deploy Specialized Agent
    synthesis_result = generator.generate_and_deploy_agent(
        role_name="DatabaseMigrationSpecialist",
        purpose="Verify schema migrations and ensure zero-downtime database upgrades",
        allowed_tools={"read_file", "list_directory"},
        skills=["database_migration_verifier"],
        version="1.0.0",
    )

    assert synthesis_result["deployed"] is True
    agent = synthesis_result["agent"]
    assert agent.role_name == "DatabaseMigrationSpecialist"
    assert synthesis_result["record"].status == AgentLifecycleStatus.PROMOTED

    # 3. Execute Goal with Synthesized Agent
    goal_res = agent.run_goal("Verify migrations in /migrations/versions")
    assert "output" in goal_res

    # 4. Synthesize Version 2.0.0
    v2_result = generator.generate_and_deploy_agent(
        role_name="DatabaseMigrationSpecialist",
        purpose="Verify schema migrations, indexes, and zero-downtime upgrades",
        allowed_tools={"read_file", "list_directory"},
        skills=["database_migration_verifier"],
        version="2.0.0",
    )
    assert v2_result["deployed"] is True

    # Active version is now 2.0.0
    assert generator.registry.get_active("DatabaseMigrationSpecialist").version == "2.0.0"

    # 5. Test Instant Rollback to 1.0.0
    rollback_ok = generator.registry.rollback("DatabaseMigrationSpecialist", "1.0.0")
    assert rollback_ok is True
    assert generator.registry.get_active("DatabaseMigrationSpecialist").version == "1.0.0"
