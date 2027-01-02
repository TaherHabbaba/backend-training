"""TaskRepository implementation that uses a JSON file."""

import json
import os
from dataclasses import replace
from pathlib import Path
from typing import List

from .errors import TodoError
from .models import Task
from .repository import TaskRepository


class JsonTaskRepository(TaskRepository):
    def __init__(self, path: Path) -> None:
        self.path = path

    def add(self, task: Task) -> Task:
        tasks = self._load()
        new_id = max((t.id for t in tasks), default=0) + 1
        new_task = replace(task, id=new_id)
        tasks.append(new_task)
        self._save(tasks)
        return new_task

    def get(self, task_id: int) -> Task:
        tasks = self._load()
        return tasks[self._index_of(tasks, task_id)]

    def list(self) -> List[Task]:
        return self._load()

    def update(self, task: Task) -> None:
        tasks = self._load()
        tasks[self._index_of(tasks, task.id)] = task
        self._save(tasks)

    def delete(self, task_id: int) -> None:
        tasks = self._load()
        del tasks[self._index_of(tasks, task_id)]
        self._save(tasks)

    @staticmethod
    def _index_of(tasks: List[Task], task_id: int) -> int:
        for index, task in enumerate(tasks):
            if task.id == task_id:
                return index
        raise TodoError(f"no task with id {task_id}")

    def _load(self) -> List[Task]:
        name = self.path.name
        try:
            with open(self.path, encoding="utf-8") as file:
                data = json.load(file)
        except FileNotFoundError:
            return []  # first run: no tasks yet
        except (ValueError, RecursionError) as error:
            raise TodoError(
                f"{name} is corrupted (invalid JSON). Fix or delete it."
            ) from error
        except OSError as error:
            raise TodoError(f"cannot read {name}: {error}") from error

        corrupted = f"{name} is corrupted (unexpected data). Fix or delete it."
        if not isinstance(data, list):
            raise TodoError(corrupted)
        try:
            tasks = [Task.from_dict(item) for item in data]
        except ValueError as error:
            raise TodoError(corrupted) from error
        if len({t.id for t in tasks}) != len(tasks):
            raise TodoError(f"{name} is corrupted (duplicate ids).")
        return tasks

    def _save(self, tasks: List[Task]) -> None:
        temp_file = self.path.with_suffix(".tmp")
        try:
            with open(temp_file, "w", encoding="utf-8") as file:
                json.dump(
                    [t.to_dict() for t in tasks], file, ensure_ascii=False, indent=2
                )
            os.replace(temp_file, self.path)  # never leaves a half written file
        except (OSError, ValueError) as error:
            raise TodoError(f"cannot save {self.path.name}: {error}") from error
