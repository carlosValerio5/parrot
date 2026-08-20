import json
from datetime import date
from pathlib import Path

from .models import Assignment


def load_state(state_file: Path) -> dict:
    if not state_file.exists():
        return {}
    with open(state_file) as f:
        return json.load(f)


def save_state(state_file: Path, state: dict) -> None:
    with open(state_file, "w") as f:
        json.dump(state, f, indent=2, sort_keys=True)


def assignments_to_notify(
    assignments: list[Assignment], state: dict, days_ahead: int, today: date
) -> list[Assignment]:
    """New assignments, plus pending ones due soon that haven't been
    notified about yet today."""
    to_notify = []
    for a in assignments:
        if a.due_date < today:
            continue

        entry = state.get(a.id)
        is_new = entry is None
        is_due_soon = (a.due_date - today).days <= days_ahead
        already_notified_today = entry and entry.get("last_notified") == today.isoformat()

        if is_new or (is_due_soon and not already_notified_today):
            to_notify.append(a)

    return to_notify


def record_notified(assignments: list[Assignment], state: dict, today: date) -> dict:
    for a in assignments:
        entry = state.get(a.id, {"first_seen": today.isoformat()})
        entry["last_notified"] = today.isoformat()
        entry["title"] = a.title
        entry["due_date"] = a.due_date.isoformat()
        state[a.id] = entry
    return state
