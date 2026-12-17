"""Unit tests for aurix.agent_factory.skill_factory."""

from aurix.agent_factory.skill_factory import SkillFactory, SkillDefinition, SkillParameter


def test_skill_factory_compile_from_yaml():
    yaml_content = """
    name: sql_injection_scanner
    version: 1.2.0
    description: Inspects code patterns for raw string formatting in database queries
    required_tools:
      - read_file
      - list_directory
    parameters:
      - name: target_directory
        param_type: string
        description: Directory to inspect
        required: true
      - name: strict_mode
        param_type: boolean
        required: false
        default: true
    instructions: |
      Search all .py files for cursor.execute formatted with % or f-strings.
    validation_criteria:
      - Must flag f-strings inside cursor.execute
    """

    factory = SkillFactory()
    skill = factory.compile_from_yaml(yaml_content)

    assert skill.definition.name == "sql_injection_scanner"
    assert skill.definition.version == "1.2.0"
    assert "read_file" in skill.definition.required_tools

    # Validate inputs
    errs = skill.validate_inputs({"target_directory": "/app/src"})
    assert len(errs) == 0

    # Missing required parameter error
    missing_errs = skill.validate_inputs({})
    assert len(missing_errs) == 1
    assert "target_directory" in missing_errs[0]

    # Format prompt
    prompt = skill.format_prompt({"target_directory": "/app/src"})
    assert "Skill: sql_injection_scanner" in prompt
    assert "Instructions:" in prompt


def test_skill_registry_lookup():
    factory = SkillFactory()
    skill_def = SkillDefinition(
        name="log_analyzer",
        version="2.0.0",
        description="Analyzes production error logs",
        instructions="Filter for 5xx status codes.",
    )
    factory.register_skill(skill_def)

    retrieved = factory.get_skill("log_analyzer")
    assert retrieved is not None
    assert retrieved.definition.version == "2.0.0"

    versioned_retrieved = factory.get_skill("log_analyzer:2.0.0")
    assert versioned_retrieved is not None
