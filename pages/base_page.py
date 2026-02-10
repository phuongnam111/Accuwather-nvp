"""
Base Page Object – shared actions for all pages.
"""
from __future__ import annotations

from playwright.sync_api import Page, expect

from config.settings import TIMEOUT, REPORTS_DIR
from utils.logger import get_logger

log = get_logger(__name__)


class BasePage:
    """Provides common browser helpers used by every page object."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.page.set_default_timeout(TIMEOUT)

    # ── Navigation ────────────────────────────────────────────────
    def navigate(self, url: str) -> None:
        log.info("Navigating to %s", url)
        self.page.goto(url, wait_until="load", timeout=TIMEOUT)

    def get_title(self) -> str:
        return self.page.title()

    def get_current_url(self) -> str:
        return self.page.url

    # ── Element helpers ───────────────────────────────────────────
    def click(self, selector: str) -> None:
        self.page.locator(selector).click()

    def fill(self, selector: str, text: str) -> None:
        self.page.locator(selector).fill(text)

    def get_text(self, selector: str) -> str:
        el = self.page.locator(selector)
        el.wait_for(state="visible", timeout=TIMEOUT)
        return el.inner_text().strip()

    def get_text_or_default(self, selector: str, default: str = "N/A") -> str:
        try:
            return self.get_text(selector)
        except Exception:
            log.warning("Element not found: %s – returning default", selector)
            return default

    def is_visible(self, selector: str, timeout: int = 5_000) -> bool:
        try:
            self.page.locator(selector).wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    # ── Waits ─────────────────────────────────────────────────────
    def wait_for_selector(self, selector: str) -> None:
        self.page.locator(selector).wait_for(state="visible", timeout=TIMEOUT)

    def wait_for_load(self) -> None:
        """Wait for DOM to be ready. Avoid 'networkidle' – AccuWeather
        loads many ad/tracking scripts that never fully settle."""
        self.page.wait_for_load_state("domcontentloaded")

    # ── Screenshots ───────────────────────────────────────────────
    def take_screenshot(self, name: str = "screenshot") -> str:
        path = str(REPORTS_DIR / f"{name}.png")
        self.page.screenshot(path=path)
        log.info("Screenshot saved: %s", path)
        return path

    # ── Snapshot on failure ───────────────────────────────────────
    def snapshot_on_failure(self, test_name: str) -> str | None:
        from datetime import datetime

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = test_name.replace("/", "_").replace("::", "__")
        base = f"FAILED__{safe_name}__{ts}"

        # Screenshot (.png)
        screenshot_path = str(REPORTS_DIR / f"{base}.png")
        try:
            self.page.screenshot(path=screenshot_path, full_page=True)
            log.error("📸 Failure screenshot saved: %s", screenshot_path)
        except Exception as exc:
            log.error("Could not capture screenshot: %s", exc)
            screenshot_path = None

        # HTML snapshot (.html) – useful for debugging DOM issues
        html_path = str(REPORTS_DIR / f"{base}.html")
        try:
            content = self.page.content()
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(content)
            log.error("📄 Failure HTML saved: %s", html_path)
        except Exception as exc:
            log.error("Could not capture HTML snapshot: %s", exc)

        return screenshot_path

    # ── Ad / popup handling ───────────────────────────────────────
    def dismiss_all_popups(self) -> None:
        """Dismiss cookie banner + Google Ads interstitial."""
        self._dismiss_cookie_banner()
        self._dismiss_google_ads()

    def _dismiss_cookie_banner(self) -> None:
        """Dismiss the AccuWeather 'Privacy Promise' banner."""
        selectors = [
            'button:has-text("Accept")',
            'button:has-text("I Understand")',
            'button:has-text("I Accept")',
            'button:has-text("Agree")',
            '[data-testid="accept-btn"]',
        ]
        for sel in selectors:
            if self.is_visible(sel, timeout=5_000):
                self.click(sel)
                log.info("Cookie banner dismissed via: %s", sel)
                self.page.wait_for_timeout(1_000)
                return
        log.info("No cookie banner detected")

    def _dismiss_google_ads(self) -> None:
        try:
            ad_iframes = self.page.locator(
                'iframe[name*="google_ads_iframe"][name*="interstitial"]'
            ).all()

            for iframe in ad_iframes:
                if not iframe.is_visible():
                    continue
                frame = iframe.content_frame
                if frame is None:
                    continue

                # Try to find and click the "Close ad" button inside iframe
                close_btns = [
                    frame.get_by_role("button", name="Close ad"),
                    frame.get_by_role("button", name="Close"),
                    frame.locator("#dismiss-button"),
                    frame.locator("[aria-label='Close']"),
                    frame.locator(".close-button"),
                ]
                for btn in close_btns:
                    try:
                        btn.click(timeout=3_000)
                        log.info("Google Ad interstitial dismissed")
                        self.page.wait_for_timeout(1_000)
                        return
                    except Exception:
                        continue

        except Exception:
            pass

        # Fallback: press Escape to dismiss overlay ads
        try:
            self.page.keyboard.press("Escape")
            self.page.wait_for_timeout(500)
        except Exception:
            pass

        log.info("No Google Ad interstitial found or already dismissed")