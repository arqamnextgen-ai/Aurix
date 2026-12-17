"""Unit tests for aurix.agent_factory.generator."""

from aurix.agent_factory.generator import DynamicAgentGenerator
from aurix.agent_factory.skill_factory import SkillDefinition


def test_dynamic_agent_generator_synthesis_and_deployment():
    generator = DynamicAgentGenerator()

    # Register a skill
    generator.skill_factory.register_skill(
        SkillDefinition(
            name="api_route_checker",
            version="1.0.0",
            description="Checks API route paths",
            instructions="Inspect FastAPI decorators.",
        )
    )

    # Generate and deploy a new specialized agent
    result = generator.generate_and_deploy_agent(
        role_name="APISecurityAuditor",
        purpose="Verify API route authorizations and paths",
        allowed_tools={"read_file", "list_directory"},
        skills=["api_route_checker"],
        version="1.0.0",
    )

    assert result["deployed"] is True
    assert result["agent"] is not None
    assert result["record"].role_name == "APISecurityAuditor"
    assert "api_route_checker" in result["record"].skills
    assert result["evaluation"].security_violations == 0

    # Ensure agent is registered in catalog
    active = generator.registry.get_active("APISecurityAuditor")
    assert active is not None
    assert active.version == "1.0.0"
