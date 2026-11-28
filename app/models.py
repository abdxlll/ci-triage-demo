"""Pydantic v2 request/response models."""

from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.utils import parse_due_date


class TaskStatus(str, Enum):
    """Lifecycle state of a task. Subclasses str so values serialize as plain strings."""

    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class TaskCreate(BaseModel):
    """Request body for POST /tasks."""

    # Strip whitespace before validation so a title of "   " fails min_length.
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    description: str = ""
    priority: int = Field(default=3, ge=1, le=5)  # 1 = most urgent
    status: TaskStatus = TaskStatus.todo
    due_date: date | None = None

    # mode="before" runs ahead of Pydantic's own date parsing, so relative
    # inputs like "tomorrow" are converted before type checking.
    @field_validator("due_date", mode="before")
    @classmethod
    def _parse_due_date(cls, value):
        return parse_due_date(value)


class TaskUpdate(BaseModel):
    """Request body for PATCH /tasks/{id}. Every field is optional; only sent fields change."""

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    priority: int | None = Field(default=None, ge=1, le=5)
    status: TaskStatus | None = None
    due_date: date | None = None

    @field_validator("due_date", mode="before")
    @classmethod
    def _parse_due_date(cls, value):
        return parse_due_date(value)


class Task(BaseModel):
    """A stored task, as returned by the API."""

    id: int
    title: str
    description: str
    priority: int
    status: TaskStatus
    due_date: date | None
    created_at: datetime
