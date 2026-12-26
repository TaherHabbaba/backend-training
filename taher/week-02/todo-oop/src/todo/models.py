"""models.py - what a task IS. No files, no JSON reading, no printing here."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum
from typing import Any, Literal, Optional

PriorityName = Literal["low", "medium", "high"]
StatusName = Literal["pending", "done"]


class Priority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @property
    def rank(self) -> int:
        """Used for sorting: a bigger number means more important."""
        return list(Priority).index(self)


class Status(Enum):
    PENDING = "pending"
    DONE = "done"


def parse_date(text: str) -> date:
    """Turn 'YYYY-MM-DD' into a date. Raises ValueError if it is not real."""
    return datetime.strptime(text, "%Y-%m-%d").date()


@dataclass
class Task:
    """One to-do item. @dataclass writes __init__ and __eq__ for us."""

    id: int
    title: str
    priority: Priority = Priority.MEDIUM
    due: Optional[str] = None  # 'YYYY-MM-DD' or None
    status: Status = Status.PENDING

    def __str__(self) -> str:
        """What the user sees:  #2 [ ] Buy milk (high, due 2027-01-05)"""
        box = "[x]" if self.status is Status.DONE else "[ ]"
        due = f"due {self.due}" if self.due else "no due date"
        return f"#{self.id} {box} {self.title} ({self.priority.value}, {due})"

    def __repr__(self) -> str:
        """What the developer sees while debugging."""
        return (
            f"Task(id={self.id!r}, title={self.title!r}, "
            f"priority={self.priority.name}, due={self.due!r}, "
            f"status={self.status.name})"
        )

    @property
    def is_overdue(self) -> bool:
        """True if the due date has passed and the task is not done."""
        if self.status is Status.DONE or self.due is None:
            return False
        return parse_date(self.due) < date.today()

    @classmethod
    def from_dict(cls, data: object) -> "Task":
        """Build a Task from one entry of tasks.json.

        Raises ValueError with a short reason if the entry is not valid.
        """
        if not isinstance(data, dict):
            raise ValueError(f"expected an object, got {type(data).__name__}.")

        keys = ("id", "title", "priority", "due", "done")
        missing = [key for key in keys if key not in data]
        if missing:
            raise ValueError(f"missing {', '.join(missing)}.")

        if type(data["id"]) is not int:
            raise ValueError("id must be a whole number.")
        if not isinstance(data["title"], str):
            raise ValueError("title must be text.")

        allowed = [p.value for p in Priority]
        if data["priority"] not in allowed:
            raise ValueError(f"priority must be one of {', '.join(allowed)}.")

        due = data["due"]
        if due is not None:
            if not isinstance(due, str):
                raise ValueError("due must be a date written YYYY-MM-DD or null.")
            try:
                parse_date(due)
            except ValueError as e:
                raise ValueError(f"due '{due}' is not a valid date.") from e

        if not isinstance(data["done"], bool):
            raise ValueError("done must be true or false.")

        return cls(
            id=data["id"],
            title=data["title"],
            priority=Priority(data["priority"]),
            due=due,
            status=Status.DONE if data["done"] else Status.PENDING,
        )

    def to_dict(self) -> dict[str, Any]:
        """The opposite of from_dict: the same shape tasks.json always had."""
        return {
            "id": self.id,
            "title": self.title,
            "priority": self.priority.value,
            "due": self.due,
            "done": self.status is Status.DONE,
        }
