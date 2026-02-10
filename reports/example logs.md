[2026-02-10 14:42:14] INFO     scheduler → ═══ Daily weather job started ═══
[2026-02-10 14:42:18] INFO     pages.base_page → Navigating to https://www.accuweather.com/en/vn/ho-chi-minh-city/353981/current-weather/353981
[2026-02-10 14:42:23] INFO     pages.base_page → Cookie banner dismissed via: button:has-text("Accept")
[2026-02-10 14:42:25] INFO     pages.base_page → No Google Ad interstitial found or already dismissed
[2026-02-10 14:42:27] INFO     pages.weather_page → Weather content loaded
[2026-02-10 14:42:27] INFO     pages.weather_page → Scraping weather for: Ho Chi Minh City
[2026-02-10 14:42:27] INFO     pages.weather_page → Page snapshot: Current Weather |  | 2:42 PM |  | 33°C | Mostly sunny | RealFeel® 36° | RealFeel Shade™ 34° | Max UV Index | 1.9 (Low) | Wind | N 9 km/h | Wind Gusts | 9 km/h | Humidity | 48% | Indoor Humidity | 48% (Very Humid) | Dew Point | 21° C | Pressure | ↓ 1010 mb | Cloud Cover | 30% | Visibility | 16 km | C
[2026-02-10 14:42:27] INFO     pages.weather_page → Temperature: 33°C
[2026-02-10 14:42:27] INFO     pages.weather_page → RealFeel: 36°
[2026-02-10 14:42:27] INFO     pages.weather_page → Description: Mostly sunny
[2026-02-10 14:42:27] INFO     pages.weather_page → Detail 'Wind' → N 9 km/h
[2026-02-10 14:42:27] INFO     pages.weather_page → Detail 'Wind Gusts' → 9 km/h
[2026-02-10 14:42:27] INFO     pages.weather_page → Detail 'Humidity' → 48%
[2026-02-10 14:42:27] INFO     pages.weather_page → Detail 'Dew Point' → 21° C
[2026-02-10 14:42:27] INFO     pages.weather_page → Detail 'Pressure' → ↓ 1010 mb
[2026-02-10 14:42:27] INFO     pages.weather_page → Detail 'Cloud Cover' → 30%
[2026-02-10 14:42:27] INFO     pages.weather_page → Detail 'Visibility' → 16 km
[2026-02-10 14:42:27] WARNING  pages.weather_page → Detail 'Air Quality' not found
[2026-02-10 14:42:27] INFO     pages.weather_page → Scraped → Ho Chi Minh City | Temp: 33°C | Mostly sunny
[2026-02-10 14:42:27] INFO     pages.base_page → Screenshot saved: E:\accuweather-automation\reports\daily_ho-chi-minh-city.png
[2026-02-10 14:42:27] INFO     pages.base_page → Navigating to https://www.accuweather.com/en/vn/hanoi/353412/current-weather/353412
[2026-02-10 14:42:57] INFO     pages.base_page → No cookie banner detected
[2026-02-10 14:42:58] INFO     pages.base_page → No Google Ad interstitial found or already dismissed
[2026-02-10 14:43:00] INFO     pages.weather_page → Weather content loaded
[2026-02-10 14:43:00] INFO     pages.weather_page → Scraping weather for: Hanoi
[2026-02-10 14:43:00] INFO     pages.weather_page → Page snapshot: Current Weather |  | 2:42 PM |  | 22°C | Sunny | RealFeel® 26° | RealFeel Shade™ 21° | Max UV Index | 4.2 (Moderate) | Wind | ENE 5 km/h | Wind Gusts | 6 km/h | Humidity | 70% | Indoor Humidity | 70% (Slightly Humid) | Dew Point | 16° C | Pressure | ↓ 1016 mb | Cloud Cover | 6% | Visibility | 23 km 
[2026-02-10 14:43:00] INFO     pages.weather_page → Temperature: 22°C
[2026-02-10 14:43:00] INFO     pages.weather_page → RealFeel: 26°
[2026-02-10 14:43:00] INFO     pages.weather_page → Description: Sunny
[2026-02-10 14:43:00] INFO     pages.weather_page → Detail 'Wind' → ENE 5 km/h
[2026-02-10 14:43:00] INFO     pages.weather_page → Detail 'Wind Gusts' → 6 km/h
[2026-02-10 14:43:00] INFO     pages.weather_page → Detail 'Humidity' → 70%
[2026-02-10 14:43:00] INFO     pages.weather_page → Detail 'Dew Point' → 16° C
[2026-02-10 14:43:00] INFO     pages.weather_page → Detail 'Pressure' → ↓ 1016 mb
[2026-02-10 14:43:00] INFO     pages.weather_page → Detail 'Cloud Cover' → 6%
[2026-02-10 14:43:00] INFO     pages.weather_page → Detail 'Visibility' → 23 km
[2026-02-10 14:43:00] WARNING  pages.weather_page → Detail 'Air Quality' not found
[2026-02-10 14:43:00] INFO     pages.weather_page → Scraped → Hanoi | Temp: 22°C | Sunny
[2026-02-10 14:43:00] INFO     pages.base_page → Screenshot saved: E:\accuweather-automation\reports\daily_hanoi.png
[2026-02-10 14:43:07] INFO     utils.google_sheets → ✓ Google Sheets connected: https://docs.google.com/spreadsheets/d/1YxcMU9IJFWj6O81XyzHx3hu9CMfJMko_eOtLzcn3eCE
[2026-02-10 14:43:07] INFO     utils.google_sheets → ✓ 2 row(s) → Google Sheets | https://docs.google.com/spreadsheets/d/1YxcMU9IJFWj6O81XyzHx3hu9CMfJMko_eOtLzcn3eCE
[2026-02-10 14:43:07] INFO     scheduler → 📊 Google Sheets: https://docs.google.com/spreadsheets/d/1YxcMU9IJFWj6O81XyzHx3hu9CMfJMko_eOtLzcn3eCE
[2026-02-10 14:43:07] INFO     scheduler → ═══ Job complete – 2 records saved ═══
[2026-02-10 14:43:07] INFO     scheduler → 🧹 Cleared 3 __pycache__ directory(ies)
PS E:\accuweather-automation> 