"""
Search Page Object – handles the AccuWeather homepage search flow.
"""
from __future__ import annotations

from playwright.sync_api import Page

from config.settings import search_url
from pages.base_page import BasePage
from utils.logger import get_logger

log = get_logger(__name__)


class SearchPage(BasePage):
    """Interact with the AccuWeather search bar."""

    # ── Selectors (from codegen) ─────────────────────────────────
    SEARCH_INPUT = 'input[name="query"]'

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def open(self) -> "SearchPage":
        self.navigate(search_url())
        self.dismiss_all_popups()
        return self

    def search_city(self, city_name: str) -> "SearchPage":
        log.info("Searching for city: %s", city_name)
        search_box = self.page.get_by_role("textbox", name="Address, City or Zip Code")
        search_box.click()
        search_box.fill(city_name)
        self.page.wait_for_timeout(2_000)
        return self

    def select_first_result(self) -> None:
        log.info("Selecting first search result")
        self.page.locator(".search-results a, .locations-list a").first.click()
        self.wait_for_load()