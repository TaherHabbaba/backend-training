"""Shared fixtures. pytest loads this file by itself; tests only name a fixture."""

from __future__ import annotations

import builtins
from dataclasses import replace

import pytest

from todo.errors import TaskNotFound
from todo.models import Task
from todo.repository import TaskRepository
from todo.service import TaskService


class InMemoryTaskRepository(TaskRepository):
    """A fake repository: tasks live in a dictionary, no file is touched."""

    def __init__(self) -> None:
        self.tasks: dict[int, Task] = {}
        self.next_id = 1

    def add(self, task: Task) -> Task:
        stored = replace(task, id=self.next_id)
        self.tasks[stored.id] = stored
        self.next_id += 1
        return stored

    def get(self, task_id: int) -> Task:
        if task_id not in self.tasks:
            raise TaskNotFound(f"No task with id {task_id}.")
        return self.tasks[task_id]

    def list(self) -> builtins.list[Task]:
        return builtins.list(self.tasks.values())

    def update(self, task: Task) -> None:
        self.get(task.id)
        self.tasks[task.id] = task

    def delete(self, task_id: int) -> Task:
        task = self.get(task_id)
        del self.tasks[task_id]
        return task


@pytest.fixture
def service() -> TaskService:
    """A new, empty service for every test."""
    return TaskService(InMemoryTaskRepository())
