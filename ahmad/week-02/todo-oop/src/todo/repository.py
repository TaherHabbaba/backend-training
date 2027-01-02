"""Storage interface: what a repository can do, not how it does it."""

from abc import abstractmethod
from typing import List, Protocol

from .models import Task


class TaskRepository(Protocol):
    @abstractmethod
    def add(self, task: Task) -> Task:
        """Store a new task, assign it an id and return it."""

    @abstractmethod
    def get(self, task_id: int) -> Task:
        """Return one task, or raise TodoError."""

    @abstractmethod
    def list(self) -> List[Task]:
        """Return all tasks."""

    @abstractmethod
    def update(self, task: Task) -> None:
        """Save changes to an existing task."""

    @abstractmethod
    def delete(self, task_id: int) -> None:
        """Remove a task, or raise TodoError."""
