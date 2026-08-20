"""Direct HTTP client for the portal's internal calendar API.

This is a template, not a working implementation — the real endpoint,
auth flow, and response shape depend on what `scripts/find_api.py` turns
up for your specific portal. Fill in the three pieces below once you know
them, then set FETCH_METHOD=api in .env to use this instead of the
Playwright scraper.

A common pattern once you have discovered a JSON endpoint: log in once
with Playwright (or a single `requests` POST to the login form) to obtain
a session cookie, then reuse that cookie for plain HTTP GETs against the
calendar API on each run — much cheaper than driving a full browser every
time.
"""

import requests

from .config import Settings
from .models import Assignment


def _get_session(settings: Settings) -> requests.Session:
    """Log in and return an authenticated session.

    TODO: replace with the real login request your portal expects, e.g.:

        session = requests.Session()
        session.post(settings.portal_login_url, data={
            "username": settings.portal_username,
            "password": settings.portal_password,
        })
        return session
    """
    raise NotImplementedError(
        "Fill in _get_session() once you've found the portal's login "
        "endpoint (see scripts/find_api.py output)."
    )


def fetch_assignments_via_api(settings: Settings) -> list[Assignment]:
    """TODO: replace with the real calendar API call, e.g.:

        session = _get_session(settings)
        resp = session.get(settings.portal_calendar_url)
        resp.raise_for_status()
        data = resp.json()
        return [
            Assignment(
                title=item["title"],
                course=item.get("course", ""),
                due_date=datetime.fromisoformat(item["due_date"]).date(),
            )
            for item in data["events"]
        ]
    """
    raise NotImplementedError(
        "fetch_assignments_via_api() is a template — fill it in once "
        "scripts/find_api.py has shown you the real endpoint and response "
        "shape, then set FETCH_METHOD=api in .env."
    )
