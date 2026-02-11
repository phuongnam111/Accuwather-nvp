from __future__ import annotations

import argparse
import shutil
import time
from pathlib import Path

import schedule
from playwright.sync_api import sync_playwright

from config.settings import CITIES, HEADLESS, SCHEDULE_TIME
from pages.weather_page import WeatherPage, WeatherData
from utils.browser_setup import get_browser_args, setup_browser_context
from utils.google_sheets import GoogleSheetsClient
from utils.logger import get_logger

log = get_logger("scheduler")


def clear_pycache() -> None:
    """Remove all __pycache__ directories in the project."""
    project_root = Path(__file__).parent
    removed_count = 0
    
    for pycache_dir in project_root.rglob("__pycache__"):
        try:
            shutil.rmtree(pycache_dir)
            removed_count += 1
            log.debug("Removed: %s", pycache_dir)
        except Exception as exc:
            log.warning("Failed to remove %s: %s", pycache_dir, exc)
    
    if removed_count > 0:
        log.info("🧹 Cleared %d __pycache__ directory(ies)", removed_count)


def run_daily_job() -> None:
    """Scrape weather for all cities and push to Google Sheets."""
    log.info("═══ Daily weather job started ═══")
    results: list[WeatherData] = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            headless=HEADLESS,
            args=get_browser_args(),
        )
        ctx, page = setup_browser_context(browser)

        wp = WeatherPage(page)

        for city in CITIES:
            try:
                wp.open_city_weather(city)
                data = wp.scrape_weather(city)
                results.append(data)
                wp.take_screenshot(f"daily_{city.slug}")
            except Exception as exc:
                log.error("Failed to scrape %s: %s", city.name, exc)

        page.close()
        ctx.close()
        browser.close()

    if results:
        gs = GoogleSheetsClient()
        gs.append_many(results)

        url = gs.get_sheet_url()
        if url:
            log.info("📊 Google Sheets: %s", url)
        else:
            log.info("📄 Data saved to: reports/weather_data.csv")

        log.info("═══ Job complete – %d records saved ═══", len(results))
    else:
        log.warning("═══ Job complete – no data scraped ═══")
    
    # Clear pycache after job completes
    clear_pycache()


def main() -> None:
    parser = argparse.ArgumentParser(description="AccuWeather daily scheduler")
    parser.add_argument("--now", action="store_true", help="Run once immediately")
    args = parser.parse_args()

    if args.now:
        run_daily_job()
        return

    log.info("Scheduler started – job runs daily at %s", SCHEDULE_TIME)
    schedule.every().day.at(SCHEDULE_TIME).do(run_daily_job)

    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    main()