from __future__ import annotations

import pytest
from playwright.sync_api import sync_playwright, Browser, Page

from config.settings import HEADLESS, VIEWPORT
from pages.base_page import BasePage
from utils.browser_setup import get_browser_args, setup_browser_context
from utils.logger import get_logger

log = get_logger("conftest")

# ── Store the active page per test for the hook to access ─────
_active_pages: dict[str, Page] = {}


@pytest.fixture(scope="session")
def browser():
    """Launch a Chromium browser once per test session."""
    pw = sync_playwright().start()
    b = pw.chromium.launch(
        headless=HEADLESS,
        args=get_browser_args(),
    )
    yield b
    b.close()
    pw.stop()


@pytest.fixture()
def page(request, browser: Browser) -> Page:
    """Create a fresh browser context & page for each test."""
    ctx, p = setup_browser_context(browser)

    _active_pages[request.node.nodeid] = p
    yield p
    _active_pages.pop(request.node.nodeid, None)
    p.close()
    ctx.close()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  Pytest hook – auto snapshot when any test fails
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Capture screenshot + HTML snapshot automatically when a test fails.
    The artifacts are saved under reports/FAILED__<test_name>__<timestamp>.*
    """
    outcome = yield
    report = outcome.get_result()

    # Only act on the actual test call phase (not setup/teardown)
    if report.when != "call" or not report.failed:
        return

    active_page = _active_pages.get(item.nodeid)
    if active_page is None or active_page.is_closed():
        log.warning("No active page for failed test: %s", item.nodeid)
        return

    bp = BasePage(active_page)
    screenshot_path = bp.snapshot_on_failure(item.nodeid)

    if screenshot_path:
        report.extra_info = getattr(report, "extra_info", {})
        report.extra_info["screenshot"] = screenshot_path