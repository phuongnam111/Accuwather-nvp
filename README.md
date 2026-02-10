# 🌦️ AccuWeather Automation – Playwright + Python (POM)

Automation testing project: scrape daily weather data for **Ho Chi Minh City** and **Hanoi** from [AccuWeather](https://www.accuweather.com/en/), then write results to **Google Sheets**.

---

## 📁 Project Structure

```
accuweather-automation/
│
├── config/
│   ├── __init__.py
│   ├── settings.py                  # URLs, credentials, constants
│   └── google_credentials.json      # Google Service Account key (not commit)
│
├── pages/
│   ├── __init__.py
│   ├── base_page.py                 # Base page + ad/popup handling
│   ├── search_page.py               # Search bar flow
│   └── weather_page.py              # Scrape weather data
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py                  # Pytest fixtures + auto-screenshot
│   └── test_weather_scraper.py      # Test cases
│
├── utils/
│   ├── __init__.py
│   ├── google_sheets.py             # Google Sheets + CSV fallback
│   └── logger.py                    # Logging
│
├── reports/                         # Screenshots, CSV, HTML dumps
│
├── Dockerfile                       # ← NEW
├── docker-compose.yml               # ← NEW
├── .dockerignore                    # ← NEW
├── requirements.txt
├── pytest.ini
├── scheduler.py                     # Daily job runner
├── debug_inspect.py                 # Debug selectors
└── README.md

## 🚀 Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Configure Google Sheets API
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project → Enable **Google Sheets API** & **Google Drive API**
3. Create a **Service Account** → Download JSON key
4. Save as `config/google_credentials.json`
5. Create a Google Spreadsheet named `AccuWeather_Daily_Report`
6. Share it with the service account email (found in JSON key)

### 3. Run tests
```bash
# All tests (excluding Google Sheets integration)
pytest tests/ -v -m "not integration"

# Only scraping tests
pytest tests/ -v -k "scrape"

# Full E2E including Google Sheets
pytest tests/ -v -m "integration"

# Specific city
pytest tests/ -v -k "hcm"
```

### 4. Run daily scheduler
```bash
# Run once immediately
python scheduler.py --now

# Run on schedule (default: 07:00 daily)
python scheduler.py
```

## 📊 Test Cases

| ID | Test Case | Description |
|----|-----------|-------------|
| TC-01 | Page Load | Verify weather page loads for HCM & Hanoi |
| TC-02 | Data Scraping | Scrape temp, humidity, wind, etc. and validate |
| TC-03 | Search Flow | Search city via search bar → navigate to result |
| TC-04 | Google Sheets E2E | Scrape all cities → write rows to spreadsheet |
| TC-05 | Screenshot | Capture screenshots for evidence |

## 🔧 Configuration

Edit `config/settings.py` to customize:
- **Cities**: Add more cities with `City(name, location_id, slug)`
- **Schedule time**: Change `SCHEDULE_TIME = "07:00"`
- **Headless mode**: Toggle `HEADLESS = True/False`
- **Spreadsheet name**: Update `SPREADSHEET_NAME`

## ⚠️ Notes

- AccuWeather uses dynamic rendering; selectors may need periodic updates
- The free tier of AccuWeather may show consent banners – handled automatically
- Google Sheets API has a 60 requests/min quota – sufficient for daily runs
- Run `playwright install` after first pip install to download browser binaries

#running in local 
python scheduler.py --now

#running with docker:
🐳
Build image
bashdocker compose build

--run scrape
bashdocker compose run --rm scraper

--
run scheduler daemon (daily auto at example: 7:00)
bashdocker compose up -d scheduler

---run tests

bash# Unit tests (not used Google Sheets)
docker compose run --rm test

# Full E2E (Google Sheets)
docker compose run --rm test-e2e
--Verify Google Sheets setup
bashdocker compose run --rm verify
--view logs scheduler
bashdocker compose logs -f scheduler
--stop scheduler
bashdocker compose down

#
google sheet file:
https://docs.google.com/spreadsheets/d/1YxcMU9IJFWj6O81XyzHx3hu9CMfJMko_eOtLzcn3eCE/edit?gid=1101317473#gid=1101317473