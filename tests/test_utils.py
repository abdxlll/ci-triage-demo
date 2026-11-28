"""Unit tests for the pure helpers in app.utils."""

from datetime import date

import pytest

from app.utils import parse_due_date, search_tasks, sort_tasks

# Fixed reference date so relative-date tests don't depend on when they run.
TODAY = date(2026, 11, 25)


def make_task(id, priority=3, due_date=None, title="task", description=""):
    return {"id": id, "priority": priority, "due_date": due_date,
            "title": title, "description": description}


def test_parse_today():
    assert parse_due_date("today", today=TODAY) == TODAY


def test_parse_tomorrow():
    assert parse_due_date("tomorrow", today=TODAY) == date(2026, 11, 26)


def test_parse_is_case_and_whitespace_insensitive():
    assert parse_due_date("  Tomorrow ", today=TODAY) == date(2026, 11, 26)


def test_parse_in_n_days():
    assert parse_due_date("in 10 days", today=TODAY) == date(2026, 12, 5)


def test_parse_iso_date():
    assert parse_due_date("2026-12-01") == date(2026, 12, 1)


def test_parse_none_passes_through():
    assert parse_due_date(None) is None


def test_parse_invalid_raises():
    with pytest.raises(ValueError, match="Unrecognized due date"):
        parse_due_date("someday")


def test_sort_by_priority_most_urgent_first():
    tasks = [make_task(1, priority=3), make_task(2, priority=1), make_task(3, priority=5)]
    assert [t["id"] for t in sort_tasks(tasks, by="priority")] == [2, 1, 3]


def test_sort_by_due_date_puts_missing_dates_last():
    tasks = [
        make_task(1, due_date=None),
        make_task(2, due_date=date(2026, 12, 10)),
        make_task(3, due_date=date(2026, 12, 1)),
    ]
    assert [t["id"] for t in sort_tasks(tasks, by="due_date")] == [3, 2, 1]


def test_sort_unknown_key_raises():
    with pytest.raises(ValueError):
        sort_tasks([], by="color")


def test_search_matches_title_and_description_case_insensitive():
    tasks = [
        make_task(1, title="Buy MILK"),
        make_task(2, title="Gym", description="leg day, then milk"),
        make_task(3, title="Read book"),
    ]
    assert [t["id"] for t in search_tasks(tasks, "milk")] == [1, 2]


def test_search_no_match_returns_empty():
    assert search_tasks([make_task(1, title="Gym")], "groceries") == []
