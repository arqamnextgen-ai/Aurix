"""Unit tests for aurix.agent_factory.registry."""

from aurix.agent_factory.registry import DynamicAgentRegistry, AgentLifecycleStatus
from aurix.agent_factory.spec import AgentSpec


def test_agent_registry_versioning_and_promotion():
    registry = DynamicAgentRegistry()

    spec_v1 = AgentSpec(
        role_name="SecurityAuditor",
        purpose="Scan repository for auth issues",
        system_prompt="Audit auth",
    )
    spec_v2 = AgentSpec(
        role_name="SecurityAuditor",
        purpose="Scan repository for auth issues and CVEs",
        system_prompt="Audit auth and CVEs",
    )

    # Register v1.0.0
    rec_v1 = registry.register(spec_v1, version="1.0.0", status=AgentLifecycleStatus.TESTED)
    assert rec_v1.version == "1.0.0"
    assert rec_v1.status == AgentLifecycleStatus.TESTED

    # Register v2.0.0
    rec_v2 = registry.register(spec_v2, version="2.0.0", status=AgentLifecycleStatus.EXPERIMENTAL)
    assert rec_v2.version == "2.0.0"

    # Promote v2.0.0 to production
    promoted = registry.promote("SecurityAuditor", "2.0.0")
    assert promoted is True

    active = registry.get_active("SecurityAuditor")
    assert active is not None
    assert active.version == "2.0.0"
    assert active.status == AgentLifecycleStatus.PROMOTED

    # Rollback to v1.0.0
    rolled_back = registry.rollback("SecurityAuditor", "1.0.0")
    assert rolled_back is True
    assert registry.get_active("SecurityAuditor").version == "1.0.0"
