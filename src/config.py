import os
from dataclasses import dataclass
from pathlib import Path

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


@dataclass
class Settings:
    portal_login_url: str
    portal_calendar_url: str
    portal_username: str
    portal_password: str
    reminder_days_ahead: int
    smtp_host: str
    smtp_port: int
    smtp_user: str
    smtp_password: str
    email_from: str
    email_to: str
    headless: bool
    state_file: Path
    fetch_method: str
    selectors: dict | None


def _require(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def load_settings() -> Settings:
    fetch_method = os.environ.get("FETCH_METHOD", "playwright")

    selectors = None
    if fetch_method == "playwright":
        selectors_path = ROOT / "config" / "selectors.yaml"
        if not selectors_path.exists():
            raise RuntimeError(
                "config/selectors.yaml not found. Copy config/selectors.example.yaml "
                "to config/selectors.yaml and fill in your portal's real selectors."
            )
        with open(selectors_path) as f:
            selectors = yaml.safe_load(f)

    return Settings(
        portal_login_url=_require("PORTAL_LOGIN_URL"),
        portal_calendar_url=_require("PORTAL_CALENDAR_URL"),
        portal_username=_require("PORTAL_USERNAME"),
        portal_password=_require("PORTAL_PASSWORD"),
        reminder_days_ahead=int(os.environ.get("REMINDER_DAYS_AHEAD", "3")),
        smtp_host=os.environ.get("SMTP_HOST", ""),
        smtp_port=int(os.environ.get("SMTP_PORT", "587")),
        smtp_user=os.environ.get("SMTP_USER", ""),
        smtp_password=os.environ.get("SMTP_PASSWORD", ""),
        email_from=os.environ.get("EMAIL_FROM") or os.environ.get("SMTP_USER", ""),
        email_to=os.environ.get("EMAIL_TO", ""),
        headless=os.environ.get("HEADLESS", "true").lower() != "false",
        state_file=ROOT / os.environ.get("STATE_FILE", "state.json"),
        fetch_method=fetch_method,
        selectors=selectors,
    )
