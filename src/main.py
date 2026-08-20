import logging
from datetime import date

from .api_client import fetch_assignments_via_api
from .config import load_settings
from .notifier import send_digest
from .scraper import fetch_assignments as fetch_assignments_via_playwright
from .state import assignments_to_notify, load_state, record_notified, save_state

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def main() -> None:
    settings = load_settings()
    today = date.today()

    if settings.fetch_method == "api":
        assignments = fetch_assignments_via_api(settings)
    elif settings.fetch_method == "playwright":
        assignments = fetch_assignments_via_playwright(settings)
    else:
        raise RuntimeError(f"Unknown FETCH_METHOD: {settings.fetch_method!r}")
    state = load_state(settings.state_file)

    to_notify = assignments_to_notify(assignments, state, settings.reminder_days_ahead, today)

    if to_notify:
        logger.info("Sending digest for %d assignment(s)", len(to_notify))
        send_digest(settings, to_notify)
        state = record_notified(to_notify, state, today)
        save_state(settings.state_file, state)
    else:
        logger.info("Nothing new or due soon, no email sent")


if __name__ == "__main__":
    main()
