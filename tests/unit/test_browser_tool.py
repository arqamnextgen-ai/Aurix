"""Unit tests for aurix.tools.browser_tool."""

from aurix.tools.browser_tool import BrowserTool, BrowserPolicy, BrowserAction


def test_browser_domain_whitelist_enforcement():
    # Only allow specific safe domains
    policy = BrowserPolicy(allowed_domains=["github.com", "docs.python.org"])
    browser = BrowserTool(policy=policy)

    # Allowed domain
    res = browser.execute(url="https://docs.python.org/3/library", action=BrowserAction.NAVIGATE.value)
    assert res.success is True
    assert "Successfully navigated" in res.output

    # Disallowed domain must fail with security policy error
    bad_res = browser.execute(url="https://malicious-site.com/exploit", action=BrowserAction.NAVIGATE.value)
    assert bad_res.success is False
    assert "Security Policy Denied" in bad_res.error


def test_browser_actions_and_dry_run():
    browser = BrowserTool()

    nav_res = browser.execute(url="https://example.com", action="NAVIGATE", take_screenshot=True)
    assert nav_res.success is True
    assert "Screenshot captured" in nav_res.output

    text_res = browser.execute(url="https://example.com", action="EXTRACT_TEXT")
    assert text_res.success is True
    assert "Simulated rendered DOM" in text_res.output

    links_res = browser.execute(url="https://example.com", action="EXTRACT_LINKS")
    assert links_res.success is True
    assert isinstance(links_res.output, list)

    # Dry run
    dry_res = browser.dry_run(url="https://example.com", action="NAVIGATE")
    assert dry_res.dry_run is True
    assert "[DRY_RUN]" in dry_res.output
