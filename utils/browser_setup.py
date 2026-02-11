"""Browser setup utilities - shared between scheduler and tests."""
from __future__ import annotations

from playwright.sync_api import Browser, BrowserContext, Page

from config.settings import HEADLESS, VIEWPORT
from utils.logger import get_logger

log = get_logger(__name__)


def get_browser_args() -> list[str]:
    """Get standard browser launch arguments."""
    return [
        "--disable-blink-features=AutomationControlled",
        "--no-sandbox",
    ]


def get_context_options() -> dict:
    """Get standard browser context options."""
    return {
        "viewport": VIEWPORT,
        "locale": "en-US",
        "timezone_id": "Asia/Ho_Chi_Minh",
        "user_agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/121.0.0.0 Safari/537.36"
        ),
    }


def get_stealth_script() -> str:
    """Get stealth mode script to bypass bot detection."""
    return """
        Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
    """


def setup_ad_blocking(page: Page) -> None:
    """Setup ad blocking routes on page."""
    page.route("**/*.{png,jpg,jpeg,gif,webp}", lambda route: route.abort())
    page.route("**/google_ads_iframe*", lambda route: route.abort())
    page.route("**/doubleclick.net/**", lambda route: route.abort())
    page.route("**/googlesyndication.com/**", lambda route: route.abort())
    page.route("**/googletagmanager.com/**", lambda route: route.abort())
    page.route("**/amazon-adsystem.com/**", lambda route: route.abort())


def setup_browser_context(
    browser: Browser,
    headless: bool | None = None,
) -> tuple[BrowserContext, Page]:
    ctx = browser.new_context(**get_context_options())
    
    # Add stealth script
    ctx.add_init_script(get_stealth_script())
    
    # Create page
    page = ctx.new_page()
    
    # Setup ad blocking
    setup_ad_blocking(page)
    
    return ctx, page

