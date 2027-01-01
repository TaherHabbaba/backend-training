"""Business logic: validation, filtering and sorting. Knows nothing about storage."""

from datetime import date
from typing import List, Literal, Optional

from .errors import TodoError
from .models import Priority, Status, Task
from .repository import TaskRepository


def clean_title(title: str) -> str:
    title = title.strip()
    if not title:
        raise ValueError("title cannot be empty")
    return title


class TaskService:
    def __init__(self, repository: TaskRepository) -> None:
        self.repository = repository

    def add(
        self,
        title: str,
        priority: Priority = Priority.MEDIUM,
        due: Optional[date] = None,
    ) -> Task:
        task = Task(id=0, title=clean_title(title), priority=priority, due=due)
        return self.repository.add(task)  # the repository assigns the real id

    def list(
        self,
        status: Optional[Status] = None,
        sort: Optional[Literal["due", "priority"]] = None,
    ) -> List[Task]:
        tasks = self.repository.list()
        if status is not None:
            tasks = [t for t in tasks if t.status is status]
        if sort == "due":
            # tasks without a due date go last
            tasks.sort(key=lambda t: (t.due is None, t.due or date.max))
        elif sort == "priority":
            order = [p for p in Priority]
            tasks.sort(key=lambda t: order.index(t.priority), reverse=True)
        return tasks

    def done(self, task_id: int) -> None:
        task = self.repository.get(task_id)
        task.status = Status.DONE
        self.repository.update(task)

    def edit(
        self,
        task_id: int,
        title: Optional[str] = None,
        priority: Optional[Priority] = None,
        due: Optional[date] = None,
    ) -> None:
        if title is None and priority is None and due is None:
            raise TodoError("nothing to edit, use --title, --priority or --due")
        task = self.repository.get(task_id)
        if title is not None:
            task.title = clean_title(title)
        if priority is not None:
            task.priority = priority
        if due is not None:
            task.due = due
        self.repository.update(task)

    def delete(self, task_id: int) -> None:
        self.repository.delete(task_id)
