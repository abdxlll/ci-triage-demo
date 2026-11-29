"""Pure helper functions: due-date parsing, sorting, keyword search."""

import re
from datetime import date, datetime, timedelta

SORT_KEYS = ("created", "priority", "due_date")


def parse_due_date(value, today: date | None = None) -> date | None:
    """Turn user input like "tomorrow", "in 3 days" or "2026-12-01" into a date."""
    if value is None:
        return None
    # datetime is a subclass of date, so it must be checked first.
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value

    text = str(value).strip().lower()
    today = today or date.today()

    if text == "today":
        return today
    if text == "tomorrow":
        return today + timedelta(days=1)
    if text == "next week":
        return today + timedelta(weeks=1)

    match = re.fullmatch(r"in (\d+) days?", text)
    if match:
        return today + timedelta(days=int(match.group(1)))

    # Fall back to an ISO date (YYYY-MM-DD). Pydantic turns this ValueError into a 422.
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise ValueError(f"Unrecognized due date: {value!r}")


def sort_tasks(tasks: list[dict], by: str = "created") -> list[dict]:
    """Sort tasks. Priority 1 is the most urgent; tasks without a due date go last."""
    # Every key ends with the id as a tiebreaker so ordering is deterministic.
    if by == "created":
        return sorted(tasks, key=lambda t: t["id"])
    if by == "priority":
        return sorted(tasks, key=lambda t: (-t["priority"], t["id"]))
    if by == "due_date":
        # False < True, so tasks with a due date sort ahead of those without one.
        return sorted(
            tasks,
            key=lambda t: (t["due_date"] is None, t["due_date"] or date.max, t["id"]),
        )
    raise ValueError(f"Unknown sort key: {by!r}. Expected one of {SORT_KEYS}")


def search_tasks(tasks: list[dict], keyword: str) -> list[dict]:
    """Case-insensitive keyword match against title and description."""
    needle = keyword.strip().lower()
    return [
        t for t in tasks
        if needle in t["title"].lower() or needle in t["description"].lower()
    ]
