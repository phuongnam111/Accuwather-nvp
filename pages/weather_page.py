from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from datetime import datetime

from playwright.sync_api import Page, Locator

from config.settings import City, current_weather_url
from pages.base_page import BasePage
from utils.logger import get_logger

log = get_logger(__name__)


@dataclass
class WeatherData:
    """Structured container for scraped weather info."""
    city: str = ""
    timestamp: str = ""
    temperature: str = ""
    realfeel: str = ""
    weather_description: str = ""
    wind: str = ""
    wind_gusts: str = ""
    humidity: str = ""
    dew_point: str = ""
    pressure: str = ""
    cloud_cover: str = ""
    visibility: str = ""
    air_quality: str = ""

    def to_row(self) -> list[str]:
        return list(asdict(self).values())

    @staticmethod
    def headers() -> list[str]:
        return [
            "City", "Timestamp", "Temperature", "RealFeel",
            "Description", "Wind", "Wind Gusts", "Humidity",
            "Dew Point", "Pressure", "Cloud Cover", "Visibility",
            "Air Quality",
        ]


class WeatherPage(BasePage):
    """Navigate to a city's current-weather page and extract data."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    # ── Actions ───────────────────────────────────────────────────
    def open_city_weather(self, city: City) -> "WeatherPage":
        url = current_weather_url(city)
        self.navigate(url)
        self.dismiss_all_popups()
        self._wait_for_weather_content()
        return self

    def _wait_for_weather_content(self) -> None:
        """Wait until 'Current Weather' text is visible on the page."""
        try:
            self.page.get_by_text("Current Weather").first.wait_for(
                state="visible", timeout=15_000,
            )
            self.page.wait_for_timeout(2_000)
            log.info("Weather content loaded")
        except Exception:
            log.warning("'Current Weather' not found – fallback wait")
            self.page.wait_for_timeout(5_000)
            # Try dismissing ads again (may appear after initial load)
            self._dismiss_google_ads()
            self.page.wait_for_timeout(3_000)

    # ── Scrape ────────────────────────────────────────────────────
    def scrape_weather(self, city: City) -> WeatherData:
        log.info("Scraping weather for: %s", city.name)

        # Dump page text for debugging if needed
        self._log_page_snapshot()

        data = WeatherData(
            city=city.name,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            temperature=self._get_temperature(),
            realfeel=self._get_realfeel(),
            weather_description=self._get_description(),
            wind=self._get_detail("Wind"),
            wind_gusts=self._get_detail("Wind Gusts"),
            humidity=self._get_detail("Humidity"),
            dew_point=self._get_detail("Dew Point"),
            pressure=self._get_detail("Pressure"),
            cloud_cover=self._get_detail("Cloud Cover"),
            visibility=self._get_detail("Visibility"),
            air_quality=self._get_detail("Air Quality"),
        )

        log.info(
            "Scraped → %s | Temp: %s | %s",
            data.city, data.temperature, data.weather_description,
        )
        return data

    # ── Private: extract specific fields ──────────────────────────

    def _log_page_snapshot(self) -> None:
        """Log a brief snapshot of visible text for debugging."""
        try:
            body = self.page.locator("body").inner_text()
            # Find the "Current Weather" section
            idx = body.find("Current Weather")
            if idx >= 0:
                snippet = body[idx:idx + 500].replace("\n", " | ")
                log.info("Page snapshot: %s", snippet[:300])
            else:
                log.warning("'Current Weather' text not found in page body")
        except Exception:
            pass

    def _get_temperature(self) -> str:
        """Extract temperature near 'Current Weather' section via page text."""
        # Strategy 1 (fast): regex on page text – proven to work
        try:
            body = self.page.locator("body").inner_text()
            idx = body.find("Current Weather")
            if idx >= 0:
                section = body[idx:idx + 200]
                match = re.search(r"(-?\d+°[CF]?)", section)
                if match:
                    val = match.group(1)
                    log.info("Temperature: %s", val)
                    return val
        except Exception:
            pass

        # Strategy 2 (fallback): CSS selector
        try:
            el = self.page.locator(".temp").first
            txt = el.inner_text(timeout=3_000).strip()
            if "°" in txt:
                log.info("Temperature (css): %s", txt)
                return txt
        except Exception:
            pass

        log.warning("Could not extract temperature")
        return "N/A"

    def _get_realfeel(self) -> str:
        """Extract RealFeel temperature, e.g. '35°' from 'RealFeel® 35°'."""
        try:
            body = self.page.locator("body").inner_text()
            # Find first RealFeel occurrence (not RealFeel Shade)
            match = re.search(r"RealFeel[®™]?\s*(-?\d+°[CF]?)", body)
            if match:
                val = match.group(1)
                log.info("RealFeel: %s", val)
                return val
        except Exception as exc:
            log.warning("Could not extract RealFeel: %s", exc)

        return "N/A"

    def _get_description(self) -> str:
        try:
            body = self.page.locator("body").inner_text()
            idx = body.find("Current Weather")
            if idx >= 0:
                section = body[idx:idx + 300]
                lines = [ln.strip() for ln in section.split("\n") if ln.strip()]
                # Pattern: "Current Weather" → time → temp → description
                for i, ln in enumerate(lines):
                    if "°" in ln and re.match(r"^-?\d+°", ln):
                        # Next non-empty line after temp is the description
                        if i + 1 < len(lines):
                            desc = lines[i + 1]
                            # Validate: should be text, not a number/symbol
                            if not re.match(r"^[\d°]", desc) and len(desc) < 80:
                                log.info("Description: %s", desc)
                                return desc
        except Exception:
            pass

        log.warning("Could not extract description")
        return "N/A"

    def _get_detail(self, label: str) -> str:
        try:
            body = self.page.locator("body").inner_text()
            lines = [ln.strip() for ln in body.split("\n") if ln.strip()]

            for i, ln in enumerate(lines):
                # Exact match for the label
                if ln == label and i + 1 < len(lines):
                    val = lines[i + 1]

                    # Guard: skip if the "value" is actually another label
                    known_labels = {
                        "Wind", "Wind Gusts", "Humidity", "Indoor Humidity",
                        "Dew Point", "Pressure", "Cloud Cover", "Visibility",
                        "Cloud Ceiling", "Air Quality", "Max UV Index",
                        "RealFeel®", "RealFeel Shade™",
                    }
                    if val in known_labels:
                        continue

                    # Guard: for "Wind", skip if we accidentally matched
                    # the "Wind" inside "Wind Gusts" row
                    if label == "Wind" and i > 0 and "Gusts" in lines[i - 1]:
                        continue

                    log.info("Detail '%s' → %s", label, val)
                    return val

        except Exception as exc:
            log.warning("Could not extract '%s': %s", label, exc)

        log.warning("Detail '%s' not found", label)
        return "N/A"

    # ── Assertions ────────────────────────────────────────────────
    def assert_page_loaded(self, city: City) -> None:
        title = self.get_title().lower()
        assert city.slug.replace("-", " ") in title or city.name.lower() in title, (
            f"Expected '{city.name}' in page title, got: '{title}'"
        )
        log.info("✓ Weather page loaded for %s", city.name)

    def assert_temperature_displayed(self) -> None:
        temp = self._get_temperature()
        assert temp != "N/A" and "°" in temp, (
            f"Temperature should contain '°', got: '{temp}'"
        )
        log.info("✓ Temperature is displayed: %s", temp)