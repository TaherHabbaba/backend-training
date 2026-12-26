"""repository.py - WHERE tasks are stored. Only this file knows about JSON."""

from __future__ import annotations

import builtins
import json
from abc import ABC, abstractmethod
from dataclasses import replace
from pathlib import Path

from .errors import TaskNotFound, TasksFileCorrupt, TasksFileMissing, TodoError
from .models import Task


class TaskRepository(ABC):
    """The contract: anything that stores tasks must offer these five methods.

    It has no code of its own, so it cannot be created directly.
    """

    @abstractmethod
    def add(self, task: Task) -> Task:
        """Store a new task, give it an id and return the stored task."""

    @abstractmethod
    def get(self, task_id: int) -> Task:
        """Return one task, or raise TaskNotFound."""

    @abstractmethod
    def list(self) -> builtins.list[Task]:
        """Return all tasks in id order of creation."""

    @abstractmethod
    def update(self, task: Task) -> None:
        """Replace the stored task that has the same id."""

    @abstractmethod
    def delete(self, task_id: int) -> Task:
        """Remove a task and return it."""


class JsonTaskRepository(TaskRepository):
    """Keeps the tasks in a JSON file."""

    def __init__(self, path: Path) -> None:
        self.path = Path(path)

    def __repr__(self) -> str:
        return f"JsonTaskRepository({str(self.path)!r})"

    # ------------------------------------------------------ the five methods

    def add(self, task: Task) -> Task:
        try:
            tasks = self._load()
        except TasksFileMissing:
            tasks = []  # first task ever
        new_id = max((t.id for t in tasks), default=0) + 1
        stored = replace(task, id=new_id)  # a copy with the real id
        tasks.append(stored)
        self._save(tasks)
        return stored

    def get(self, task_id: int) -> Task:
        return self._find(self._load(), task_id)

    def list(self) -> builtins.list[Task]:
        return self._load()

    def update(self, task: Task) -> None:
        tasks = self._load()
        old = self._find(tasks, task.id)
        tasks[tasks.index(old)] = task
        self._save(tasks)

    def delete(self, task_id: int) -> Task:
        tasks = self._load()
        task = self._find(tasks, task_id)
        tasks.remove(task)
        self._save(tasks)
        return task

    # ------------------------------------------------------ private helpers

    @staticmethod
    def _find(tasks: builtins.list[Task], task_id: int) -> Task:
        for task in tasks:
            if task.id == task_id:
                return task
        raise TaskNotFound(f"No task with id {task_id}.")

    def _load(self) -> builtins.list[Task]:
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError as e:
            raise TasksFileMissing("No tasks file yet. Add a task first.") from e
        except json.JSONDecodeError as e:
            raise TasksFileCorrupt(f"tasks.json is corrupted: {e}") from e
        except UnicodeDecodeError as e:
            raise TasksFileCorrupt(
                "tasks.json is corrupted: it is not a text file."
            ) from e
        except OSError as e:
            raise TodoError(f"Cannot read tasks.json: {e.strerror}.") from e

        if not isinstance(data, list):
            raise TasksFileCorrupt("tasks.json is corrupted: expected a list of tasks.")

        tasks = []
        for position, entry in enumerate(data, start=1):
            try:
                tasks.append(Task.from_dict(entry))
            except ValueError as e:
                raise TasksFileCorrupt(
                    f"tasks.json is corrupted (entry {position}): {e}"
                ) from e

        if len({t.id for t in tasks}) != len(tasks):
            raise TasksFileCorrupt(
                "tasks.json is corrupted: two tasks share the same id."
            )
        return tasks

    def _save(self, tasks: builtins.list[Task]) -> None:
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump([t.to_dict() for t in tasks], f, indent=2, ensure_ascii=False)
        except OSError as e:
            raise TodoError(f"Cannot write tasks.json: {e.strerror}.") from e
