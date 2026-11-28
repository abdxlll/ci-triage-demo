"""FastAPI routes for the task manager."""

import os
import sqlite3
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Response

from app import db
from app.models import Task, TaskCreate, TaskStatus, TaskUpdate
from app.utils import search_tasks, sort_tasks

DB_PATH = os.environ.get("TASKS_DB", "tasks.db")

app = FastAPI(title="Task API")


def get_conn():
    """One connection per request. Tests override this to use a temp database."""
    conn = db.connect(DB_PATH)
    try:
        yield conn
    finally:
        conn.close()


# Reusable type alias: any endpoint parameter typed as Conn receives a connection.
Conn = Annotated[sqlite3.Connection, Depends(get_conn)]


@app.get("/health")
def health():
    """Liveness check."""
    return {"status": "ok"}


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task: TaskCreate, conn: Conn):
    """Create a task."""
    # mode="json" converts enums and dates to plain strings ready for SQLite.
    return db.create_task(conn, task.model_dump(mode="json"))


@app.get("/tasks", response_model=list[Task])
def list_tasks(
    conn: Conn,
    status: TaskStatus | None = None,
    sort: Literal["created", "priority", "due_date"] = "created",
    q: str | None = None,
):
    """List tasks, optionally filtered by status, searched by keyword, and sorted."""
    # Status filtering happens in SQL; search and sorting happen in Python (see utils).
    tasks = db.list_tasks(conn, status=status.value if status else None)
    if q:
        tasks = search_tasks(tasks, q)
    return sort_tasks(tasks, by=sort)


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int, conn: Conn):
    """Fetch a single task by id."""
    task = db.get_task(conn, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, changes: TaskUpdate, conn: Conn):
    """Partially update a task. Only fields present in the request body are changed."""
    # exclude_unset drops fields the client didn't send, so they aren't overwritten.
    task = db.update_task(conn, task_id, changes.model_dump(mode="json", exclude_unset=True))
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, conn: Conn):
    """Delete a task."""
    if not db.delete_task(conn, task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    return Response(status_code=204)
