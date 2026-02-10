"""
Debug script: mở trình duyệt KHÔNG headless, chờ page load xong,
rồi dump toàn bộ HTML ra file để tìm đúng selector.

Chạy:  python debug_inspect.py
"""
from playwright.sync_api import sync_playwright

URL = "https://www.accuweather.com/en/vn/ho-chi-minh-city/353981/current-weather/353981"

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=False)
    page = browser.new_page(viewport={"width": 1280, "height": 720})
    page.goto(URL, wait_until="load", timeout=60_000)

    # Dismiss cookie banner
    try:
        page.locator('button:has-text("Accept")').click(timeout=5_000)
        page.wait_for_timeout(2_000)
    except Exception:
        pass

    # Wait for page to fully render
    page.wait_for_timeout(10_000)

    # ── 1. Dump full HTML ─────────────────────────────────────
    html = page.content()
    with open("reports/page_dump.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("✅ Full HTML saved to reports/page_dump.html")

    # ── 2. Try to find the temperature element ────────────────
    print("\n🔍 Looking for temperature element...")

    # Try various selectors
    selectors_to_try = [
        ".cur-con-weather-card",
        ".current-weather",
        ".current-weather-card",
        "[data-qa='currentWeather']",
        "[class*='current']",
        "[class*='cur-con']",
        ".temp",
        ".temp-container",
        ".display-temp",
        "[class*='temp']",
        "[class*='weather-card']",
        ".detail-item",
        ".spaced-content",
        "[class*='detail']",
    ]

    for sel in selectors_to_try:
        count = page.locator(sel).count()
        if count > 0:
            txt = page.locator(sel).first.inner_text()[:80]
            print(f"  ✅ '{sel}' → {count} match(es) → \"{txt}\"")
        else:
            print(f"  ❌ '{sel}' → not found")

    # ── 3. Find elements containing temperature pattern ───────
    print("\n🌡️ Elements containing °...")
    els = page.locator("xpath=//*[contains(text(),'°')]").all()
    for i, el in enumerate(els[:15]):
        tag = el.evaluate("e => e.tagName")
        cls = el.evaluate("e => e.className")
        txt = el.inner_text().strip()[:60]
        print(f"  [{i}] <{tag}> class='{cls}' → \"{txt}\"")

    # ── 4. Find elements containing 'Wind' ────────────────────
    print("\n💨 Elements containing 'Wind'...")
    els = page.locator("xpath=//*[text()='Wind']").all()
    for i, el in enumerate(els[:10]):
        tag = el.evaluate("e => e.tagName")
        cls = el.evaluate("e => e.className")
        parent_cls = el.evaluate("e => e.parentElement?.className || ''")
        parent_txt = el.evaluate("e => e.parentElement?.innerText || ''")[:80]
        print(f"  [{i}] <{tag}> class='{cls}' parent='{parent_cls}' → \"{parent_txt}\"")

    print("\n⏳ Browser stays open. Press Ctrl+C to exit.")
    page.pause()  # Opens Playwright Inspector for manual exploration