"""Tests for the SQLite storage layer in app.db."""

from datetime import date

from app import db


def new_task(**overrides):
    data = {"title": "Write tests", "description": "", "priority": 3,
            "status": "todo", "due_date": None}
    data.update(overrides)
    return data


def test_create_and_get_task(conn):
    created = db.create_task(conn, new_task(due_date="2026-12-01"))
    fetched = db.get_task(conn, created["id"])
    assert fetched["title"] == "Write tests"
    assert fetched["due_date"] == date(2026, 12, 1)
    assert fetched["created_at"] is not None


def test_get_missing_task_returns_none(conn):
    assert db.get_task(conn, 999) is None


def test_list_tasks_filters_by_status(conn):
    db.create_task(conn, new_task(title="a", status="todo"))
    db.create_task(conn, new_task(title="b", status="done"))
    db.create_task(conn, new_task(title="c", status="done"))
    assert [t["title"] for t in db.list_tasks(conn, status="done")] == ["b", "c"]
    assert len(db.list_tasks(conn)) == 3


def test_update_task_changes_only_given_fields(conn):
    task = db.create_task(conn, new_task(priority=3))
    updated = db.update_task(conn, task["id"], {"priority": 1})
    assert updated["priority"] == 1
    assert updated["title"] == "Write tests"


def test_update_missing_task_returns_none(conn):
    assert db.update_task(conn, 999, {"priority": 1}) is None


def test_delete_task(conn):
    task = db.create_task(conn, new_task())
    assert db.delete_task(conn, task["id"]) is True
    assert db.get_task(conn, task["id"]) is None
    assert db.delete_task(conn, task["id"]) is False
