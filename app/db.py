"""SQLite storage using the standard-library sqlite3 module."""

import sqlite3
from datetime import date, datetime, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    priority    INTEGER NOT NULL,
    status      TEXT NOT NULL,
    due_date    TEXT,
    created_at  TEXT NOT NULL
)
"""

# Writable columns. Also serves as the whitelist for building UPDATE statements.
COLUMNS = ("title", "description", "priority", "status", "due_date")


def connect(path) -> sqlite3.Connection:
    """Open a connection and make sure the tasks table exists."""
    # FastAPI may run a dependency and its endpoint on different worker threads,
    # so the connection must be usable outside the thread that created it.
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row  # rows behave like dicts: row["title"]
    conn.execute(SCHEMA)
    return conn


def _row_to_dict(row: sqlite3.Row) -> dict:
    """Convert a row to a dict, parsing the ISO date strings SQLite stores."""
    task = dict(row)
    task["due_date"] = date.fromisoformat(task["due_date"]) if task["due_date"] else None
    task["created_at"] = datetime.fromisoformat(task["created_at"])
    return task


def _to_db(value):
    """SQLite has no date type, so dates are stored as ISO strings."""
    return value.isoformat() if isinstance(value, date) else value


def create_task(conn: sqlite3.Connection, data: dict) -> dict:
    """Insert a task and return it as stored, including its new id."""
    values = [_to_db(data.get(col)) for col in COLUMNS]
    created_at = datetime.now(timezone.utc).isoformat()
    cur = conn.execute(
        f"INSERT INTO tasks ({', '.join(COLUMNS)}, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (*values, created_at),
    )
    conn.commit()
    return get_task(conn, cur.lastrowid)


def get_task(conn: sqlite3.Connection, task_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return _row_to_dict(row) if row else None


def list_tasks(conn: sqlite3.Connection, status: str | None = None) -> list[dict]:
    if status:
        rows = conn.execute("SELECT * FROM tasks WHERE status = ? ORDER BY id", (status,))
    else:
        rows = conn.execute("SELECT * FROM tasks ORDER BY id")
    return [_row_to_dict(r) for r in rows.fetchall()]


def update_task(conn: sqlite3.Connection, task_id: int, changes: dict) -> dict | None:
    """Apply a partial update. Returns the updated task, or None if it doesn't exist."""
    if get_task(conn, task_id) is None:
        return None
    # Only whitelisted column names ever reach the SQL string.
    fields = [col for col in COLUMNS if col in changes]
    if fields:
        assignments = ", ".join(f"{col} = ?" for col in fields)
        values = [_to_db(changes[col]) for col in fields]
        conn.execute(f"UPDATE tasks SET {assignments} WHERE id = ?", (*values, task_id))
        conn.commit()
    return get_task(conn, task_id)


def delete_task(conn: sqlite3.Connection, task_id: int) -> bool:
    """Delete a task. Returns False if no task had that id."""
    cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    return cur.rowcount > 0
