"""Unit tests for aurix.agents.critic_agent."""

from aurix.agents.critic_agent import CriticAgent


def test_critic_rejects_unsafe_code():
    critic = CriticAgent()
    unsafe_diff = """
    + import os
    + os.system("rm -rf /")
    + eval(user_untrusted_input)
    """

    critique = critic.review_patch(unsafe_diff)
    assert critique.approved is False
    assert critique.quality_score < 0.5
    assert any("eval/exec" in f for f in critique.findings)
    assert any("destructive" in f for f in critique.findings)


def test_critic_approves_clean_surgical_patch():
    critic = CriticAgent()
    surgical_diff = """
    - if current_count > self.max_requests:
    + if current_count >= self.max_requests:
          return False
    """
    ctx = {"target_file": "rate_limiter.py", "tests_passed": True}

    critique = critic.review_patch(surgical_diff, context=ctx)
    assert critique.approved is True
    assert critique.quality_score >= 0.7
    assert any("Surgical" in s for s in critique.strengths)
    assert any("test suite passes" in s for s in critique.strengths)


def test_critic_plan_review():
    critic = CriticAgent()
    good_plan = [
        {"name": "analyze_repo"},
        {"name": "reproduce_defect"},
        {"name": "generate_patch"},
        {"name": "verify_test_suite"},
    ]
    critique = critic.review_plan(good_plan)
    assert critique.approved is True
    assert any("verification" in s for s in critique.strengths)

    unverified_plan = [{"name": "just_deploy_to_prod"}]
    bad_critique = critic.review_plan(unverified_plan)
    assert any("lacks automated verification" in f for f in bad_critique.findings)
