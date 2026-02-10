from __future__ import annotations

import pytest
from playwright.sync_api import Page

from config.settings import HCM, HANOI, CITIES, City
from pages.search_page import SearchPage
from pages.weather_page import WeatherPage, WeatherData
from utils.google_sheets import GoogleSheetsClient
from utils.logger import get_logger

log = get_logger(__name__)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  TC-01 ▸ Verify weather page loads for each city
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
class TestWeatherPageLoad:
    """Validate that AccuWeather pages load correctly."""

    @pytest.mark.parametrize("city", CITIES, ids=lambda c: c.name)
    def test_page_loads_successfully(self, page: Page, city: City):
        wp = WeatherPage(page)
        wp.open_city_weather(city)
        wp.assert_page_loaded(city)

    @pytest.mark.parametrize("city", CITIES, ids=lambda c: c.name)
    def test_temperature_is_displayed(self, page: Page, city: City):
        wp = WeatherPage(page)
        wp.open_city_weather(city)
        wp.assert_temperature_displayed()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  TC-02 ▸ Scrape weather data and validate completeness
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
class TestWeatherDataScraping:
    """Scrape current weather and verify data is not empty."""

    @pytest.mark.parametrize("city", CITIES, ids=lambda c: c.name)
    def test_scrape_returns_valid_data(self, page: Page, city: City):
        wp = WeatherPage(page)
        wp.open_city_weather(city)
        data = wp.scrape_weather(city)

        assert data.city == city.name
        assert data.timestamp != ""
        assert data.temperature != "N/A", "Temperature should not be N/A"
        assert data.weather_description != "N/A", "Description should not be N/A"

    def test_scrape_hcm_weather(self, page: Page):
        wp = WeatherPage(page)
        wp.open_city_weather(HCM)
        data = wp.scrape_weather(HCM)

        assert data.city == "Ho Chi Minh City"
        log.info("HCM → %s, %s", data.temperature, data.weather_description)

    def test_scrape_hanoi_weather(self, page: Page):
        wp = WeatherPage(page)
        wp.open_city_weather(HANOI)
        data = wp.scrape_weather(HANOI)

        assert data.city == "Hanoi"
        log.info("Hanoi → %s, %s", data.temperature, data.weather_description)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  TC-03 ▸ Search city via search bar
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
class TestSearchFlow:
    """Validate the search-bar → city → weather flow."""

    @pytest.mark.parametrize(
        "query, expected",
        [("Ho Chi Minh", "ho chi minh"), ("Hanoi", "hanoi")],
    )
    def test_search_navigates_to_city(self, page: Page, query: str, expected: str):
        sp = SearchPage(page)
        sp.open()
        sp.search_city(query)
        sp.select_first_result()

        assert expected in page.url.lower(), f"URL should contain '{expected}'"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  TC-04 ▸ Scrape + write to Google Sheets (end-to-end)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
class TestGoogleSheetsIntegration:
    """Full pipeline: scrape both cities → append to Google Sheets."""

    @pytest.mark.integration
    def test_scrape_all_cities_and_write_to_sheets(self, page: Page):
        wp = WeatherPage(page)
        gs = GoogleSheetsClient()
        results: list[WeatherData] = []

        for city in CITIES:
            wp.open_city_weather(city)
            data = wp.scrape_weather(city)
            results.append(data)
            wp.take_screenshot(f"weather_{city.slug}")

        gs.append_many(results)
        log.info("✓ End-to-end: %d cities written to Google Sheets", len(results))

        # Verify last row exists
        all_rows = gs.get_all_records()
        assert len(all_rows) > 0, "Google Sheets should have at least one row"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  TC-05 ▸ Screenshot on failure (utility test)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
class TestScreenshot:
    """Verify screenshot capture works."""

    def test_take_screenshot_on_weather_page(self, page: Page):
        wp = WeatherPage(page)
        wp.open_city_weather(HCM)
        path = wp.take_screenshot("test_hcm_current")
        assert path.endswith(".png")