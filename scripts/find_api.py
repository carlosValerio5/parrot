"""Investigate whether the portal exposes a calendar you can hit directly,
instead of scraping the rendered DOM with Playwright.

Logs in (reusing config/selectors.yaml's login selectors), then watches
every network response while the calendar page loads. It reports:

  1. Any response that looks like an ICS/webcal calendar feed link on the
     page — the best case, a single authenticated GET replaces everything.
  2. Any XHR/fetch response with a JSON body — a strong sign the calendar
     is backed by an internal API you can call directly with `requests`
     instead of a full browser.

Run this BEFORE investing more time in the Playwright DOM scraper.

Usage:
    python -m scripts.find_api
"""

import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import load_settings  # noqa: E402

ICS_PATTERN = re.compile(r'href=["\']([^"\']*\.ics[^"\']*)["\']', re.IGNORECASE)
WEBCAL_PATTERN = re.compile(r'(webcal://[^"\'\s]+)', re.IGNORECASE)


def main() -> None:
    settings = load_settings()
    sel = settings.selectors
    json_responses = []

    def on_response(response):
        content_type = response.headers.get("content-type", "")
        if "json" in content_type and response.request.resource_type in ("xhr", "fetch"):
            try:
                body = response.text()
            except Exception:
                body = "<unreadable body>"
            json_responses.append(
                {
                    "method": response.request.method,
                    "url": response.url,
                    "status": response.status,
                    "body_preview": body[:2000],
                }
            )

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=settings.headless)
        page = browser.new_page()
        page.on("response", on_response)

        print(f"Logging in to {settings.portal_login_url}")
        page.goto(settings.portal_login_url)
        page.fill(sel["login"]["username_field"], settings.portal_username)
        page.fill(sel["login"]["password_field"], settings.portal_password)
        page.click(sel["login"]["submit_button"])

        success_indicator = sel["login"].get("success_indicator")
        if success_indicator:
            page.wait_for_selector(success_indicator, timeout=15000)

        nav_link = sel["calendar"].get("nav_link")
        if nav_link:
            page.click(nav_link)
        else:
            page.goto(settings.portal_calendar_url)

        page.wait_for_timeout(3000)  # let any lazy-loaded XHRs fire

        html = page.content()
        browser.close()

    ics_links = ICS_PATTERN.findall(html) + WEBCAL_PATTERN.findall(html)

    print("\n=== ICS / webcal calendar feed links found on the page ===")
    if ics_links:
        for link in set(ics_links):
            print(f"  {link}")
        print(
            "\nIf one of these works when fetched directly (with your session "
            "cookie or a token embedded in the URL), you likely don't need "
            "Playwright OR a custom API client at all — just `requests.get()` "
            "it and parse the ICS with a library like `icalendar`."
        )
    else:
        print("  (none found)")

    print(f"\n=== JSON XHR/fetch responses seen ({len(json_responses)}) ===")
    for r in json_responses:
        print(f"  {r['status']} {r['method']} {r['url']}")

    out_path = Path(__file__).resolve().parent.parent / "api_discovery.json"
    out_path.write_text(json.dumps(json_responses, indent=2))
    print(f"\nFull response bodies written to {out_path}")
    print(
        "Inspect that file for a request/response pair that looks like "
        "calendar/assignment data. If you find one, fill in src/api_client.py "
        "using that URL and shape, then set FETCH_METHOD=api in .env."
    )


if __name__ == "__main__":
    main()
