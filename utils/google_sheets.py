"""
Google Sheets helper – appends weather data to a Google Spreadsheet.
Falls back to local CSV export if credentials are missing or invalid.
"""
from __future__ import annotations

import csv
from pathlib import Path

from config.settings import (
    GOOGLE_CREDENTIALS_FILE, SPREADSHEET_NAME, WORKSHEET_NAME, REPORTS_DIR,
)
from pages.weather_page import WeatherData
from utils.logger import get_logger

log = get_logger(__name__)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


class GoogleSheetsClient:

    def __init__(self) -> None:
        self._sheet = None
        self._spreadsheet = None
        self._csv_path = REPORTS_DIR / "weather_data.csv"
        self._init_connection()

    # ── Connection ────────────────────────────────────────────────
    def _init_connection(self) -> None:
        creds_file = Path(GOOGLE_CREDENTIALS_FILE)

        if not creds_file.exists() or creds_file.stat().st_size < 10:
            log.warning("Google credentials not found or empty → CSV fallback")
            return

        try:
            import gspread
            from google.oauth2.service_account import Credentials

            creds = Credentials.from_service_account_file(
                str(creds_file), scopes=SCOPES,
            )
            gc = gspread.authorize(creds)

            # Open spreadsheet
            try:
                self._spreadsheet = gc.open(SPREADSHEET_NAME)
            except gspread.SpreadsheetNotFound:
                self._spreadsheet = gc.create(SPREADSHEET_NAME)
                log.info("Created spreadsheet: %s", SPREADSHEET_NAME)

            # Open or create worksheet
            try:
                self._sheet = self._spreadsheet.worksheet(WORKSHEET_NAME)
            except gspread.WorksheetNotFound:
                self._sheet = self._spreadsheet.add_worksheet(
                    title=WORKSHEET_NAME, rows=2000, cols=20,
                )
                self._setup_headers()

            # Ensure headers on row 1
            row1 = self._sheet.row_values(1)
            if not row1 or row1[0] != "City":
                self._setup_headers()

            log.info(
                "✓ Google Sheets connected: %s", self._spreadsheet.url,
            )

        except ImportError:
            log.warning("gspread not installed → pip install gspread google-auth")
        except Exception as exc:
            log.warning("Google Sheets failed: %s → CSV fallback", exc)

    def _setup_headers(self) -> None:
        headers = WeatherData.headers()
        self._sheet.update("A1", [headers])
        try:
            self._sheet.format("A1:M1", {
                "textFormat": {"bold": True, "fontSize": 11},
                "backgroundColor": {"red": 0.2, "green": 0.4, "blue": 0.8},
                "horizontalAlignment": "CENTER",
            })
            self._sheet.freeze(rows=1)
        except Exception:
            pass
        log.info("Headers written")

    # ── Properties ────────────────────────────────────────────────
    @property
    def is_connected(self) -> bool:
        return self._sheet is not None

    def get_sheet_url(self) -> str | None:       # ← Đúng vị trí, đúng indent
        if self._spreadsheet:
            return self._spreadsheet.url
        return None

    # ── Public API ────────────────────────────────────────────────
    def append_weather(self, data: WeatherData) -> None:
        if self.is_connected:
            self._append_to_sheets([data])
        else:
            self._append_to_csv([data])

    def append_many(self, records: list[WeatherData]) -> None:
        if self.is_connected:
            self._append_to_sheets(records)
        else:
            self._append_to_csv(records)

    def get_all_records(self) -> list[dict]:
        if self.is_connected:
            return self._sheet.get_all_records()
        return []

    # ── Google Sheets write ───────────────────────────────────────
    def _append_to_sheets(self, records: list[WeatherData]) -> None:
        rows = [r.to_row() for r in records]
        self._sheet.append_rows(rows, value_input_option="USER_ENTERED")
        log.info(
            "✓ %d row(s) → Google Sheets | %s",
            len(rows), self._spreadsheet.url,
        )

    # ── CSV fallback ──────────────────────────────────────────────
    def _append_to_csv(self, records: list[WeatherData]) -> None:
        file_exists = self._csv_path.exists() and self._csv_path.stat().st_size > 0
        with open(self._csv_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(WeatherData.headers())
            for r in records:
                writer.writerow(r.to_row())
        log.info("✓ %d row(s) → CSV: %s", len(records), self._csv_path)