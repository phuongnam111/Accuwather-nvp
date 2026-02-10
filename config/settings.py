"""
Configuration settings for AccuWeather automation.
"""
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class City:
    name: str
    location_id: str
    slug: str


# ── Supported cities ──────────────────────────────────────────────
HCM = City(name="Ho Chi Minh City", location_id="353981", slug="ho-chi-minh-city")
HANOI = City(name="Hanoi", location_id="353412", slug="hanoi")

CITIES = [HCM, HANOI]

# ── AccuWeather URLs ──────────────────────────────────────────────
BASE_URL = "https://www.accuweather.com"

def current_weather_url(city: City) -> str:
    return f"{BASE_URL}/en/vn/{city.slug}/{city.location_id}/current-weather/{city.location_id}"

def daily_forecast_url(city: City) -> str:
    return f"{BASE_URL}/en/vn/{city.slug}/{city.location_id}/daily-weather-forecast/{city.location_id}"

def search_url() -> str:
    return f"{BASE_URL}/en/"

# ── Browser settings ──────────────────────────────────────────────
HEADLESS = True
TIMEOUT = 60_000          # ms – AccuWeather loads many ads/trackers
VIEWPORT = {"width": 1280, "height": 720}

# ── Google Sheets ─────────────────────────────────────────────────
GOOGLE_CREDENTIALS_FILE = BASE_DIR / "config" / "google_credentials.json"
SPREADSHEET_NAME = "AccuWeather_Daily_Report"
WORKSHEET_NAME = "WeatherData"

# ── Reports & Logging ────────────────────────────────────────────
REPORTS_DIR = BASE_DIR / "reports"
REPORTS_DIR.mkdir(exist_ok=True)
LOG_LEVEL = "INFO"

# ── Scheduler ─────────────────────────────────────────────────────
SCHEDULE_TIME = "07:00"   # Run daily at 7 AM