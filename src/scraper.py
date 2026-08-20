import logging
from datetime import datetime

from playwright.sync_api import sync_playwright

from .config import Settings
from .models import Assignment

logger = logging.getLogger(__name__)


def fetch_assignments(settings: Settings) -> list[Assignment]:
    sel = settings.selectors

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=settings.headless)
        page = browser.new_page()

        logger.info("Logging in to %s", settings.portal_login_url)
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

        item_selector = sel["calendar"]["assignment_item"]
        page.wait_for_selector(item_selector, timeout=15000)

        date_format = sel["calendar"]["date_format"]
        assignments = []
        for item in page.query_selector_all(item_selector):
            title_el = item.query_selector(sel["calendar"]["title"])
            date_el = item.query_selector(sel["calendar"]["due_date"])
            course_selector = sel["calendar"].get("course")
            course_el = item.query_selector(course_selector) if course_selector else None

            if not title_el or not date_el:
                continue

            title = title_el.inner_text().strip()
            date_text = date_el.inner_text().strip()
            course = course_el.inner_text().strip() if course_el else ""

            try:
                due_date = datetime.strptime(date_text, date_format).date()
            except ValueError:
                logger.warning("Skipping item with unparseable date: %r", date_text)
                continue

            assignments.append(Assignment(title=title, course=course, due_date=due_date))

        browser.close()
        logger.info("Found %d assignments", len(assignments))
        return assignments
