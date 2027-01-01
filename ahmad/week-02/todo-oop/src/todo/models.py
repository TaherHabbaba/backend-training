"""Domain model: a task and its allowed values."""

import re
from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Any, Optional


class Priority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Status(Enum):
    PENDING = "pending"
    DONE = "done"


def to_date(text: str) -> date:
    """Convert a strict YYYY-MM-DD string to a date."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        raise ValueError(f"invalid date '{text}', use YYYY-MM-DD")
    try:
        return date.fromisoformat(text)
    except ValueError as error:
        raise ValueError(f"date '{text}' does not exist") from error


@dataclass
class Task:
    id: int
    title: str
    priority: Priority = Priority.MEDIUM
    due: Optional[date] = None
    status: Status = Status.PENDING

    @property
    def is_overdue(self) -> bool:
        return (
            self.status is Status.PENDING
            and self.due is not None
            and self.due < date.today()
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Task":
        """Build a task from a dict, raising ValueError if it is invalid."""
        if not isinstance(data, dict):
            raise ValueError("task must be an object")
        task_id, title, due = data.get("id"), data.get("title"), data.get("due")
        if type(task_id) is not int or task_id < 1:
            raise ValueError("invalid id")
        if not isinstance(title, str):
            raise ValueError("invalid title")
        if due is not None and not isinstance(due, str):
            raise ValueError("invalid due date")
        return cls(
            id=task_id,
            title=title,
            priority=Priority(data.get("priority")),
            due=None if due is None else to_date(due),
            status=Status(data.get("status")),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "priority": self.priority.value,
            "due": None if self.due is None else self.due.isoformat(),
            "status": self.status.value,
        }

    def __str__(self) -> str:
        return (
            f"{self.id}. [{self.status.value}] {self.title} "
            f"(priority: {self.priority.value}, due: {self.due or '-'})"
        )

    def __repr__(self) -> str:
        return (
            f"Task(id={self.id!r}, title={self.title!r}, "
            f"priority={self.priority}, due={self.due!r}, status={self.status})"
        )
