"""service.py - the RULES of the app: checking input, filtering, sorting.

It does not import json and never opens a file. It only talks to a TaskRepository.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Literal, Optional

from .errors import InvalidInput
from .models import Priority, PriorityName, Status, StatusName, Task, parse_date
from .repository import TaskRepository

SortKey = Literal["due", "priority"]


class TaskService:
    def __init__(self, repository: TaskRepository) -> None:
        # The repository is handed in from outside (Dependency Inversion).
        self.repository = repository

    def add_task(
        self,
        title: str,
        priority: PriorityName = "medium",
        due: Optional[str] = None,
    ) -> Task:
        title = self._clean_title(title)
        due = self._check_date(due) if due else None
        task = Task(id=0, title=title, priority=Priority(priority), due=due)
        return self.repository.add(task)  # the repository gives the real id

    def list_tasks(
        self,
        status: Optional[StatusName] = None,
        sort: Optional[SortKey] = None,
    ) -> list[Task]:
        tasks = self.repository.list()

        if status:
            tasks = [t for t in tasks if t.status is Status(status)]

        if sort == "due":
            # earliest first; tasks with no due date go last
            tasks = sorted(tasks, key=lambda t: (t.due is None, t.due or ""))
        elif sort == "priority":
            tasks = sorted(tasks, key=lambda t: t.priority.rank, reverse=True)
        return tasks

    def complete_task(self, task_id: int) -> tuple[Task, bool]:
        """Mark as done. Returns (task, True if it changed, False if already done)."""
        task = self.repository.get(task_id)
        if task.status is Status.DONE:
            return task, False
        done = replace(task, status=Status.DONE)
        self.repository.update(done)
        return done, True

    def delete_task(self, task_id: int) -> Task:
        return self.repository.delete(task_id)

    def rename_task(self, task_id: int, title: str) -> tuple[str, Task]:
        """Change the title. Returns (old title, updated task)."""
        title = self._clean_title(title)
        task = self.repository.get(task_id)
        renamed = replace(task, title=title)
        self.repository.update(renamed)
        return task.title, renamed

    # ------------------------------------------------------ input checks

    @staticmethod
    def _clean_title(title: str) -> str:
        title = title.strip()
        if not title:
            raise InvalidInput("The title cannot be empty.")
        return title

    @staticmethod
    def _check_date(text: str) -> str:
        try:
            parse_date(text)
        except ValueError as e:
            raise InvalidInput(
                f"Invalid date '{text}'. "
                "Use the format YYYY-MM-DD, for example 2027-01-05."
            ) from e
        return text
