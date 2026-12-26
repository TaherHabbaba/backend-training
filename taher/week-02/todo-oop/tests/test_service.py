"""Tests for the rules in TaskService, using the fake repository."""

import pytest

from todo.errors import InvalidInput, TaskNotFound
from todo.models import Priority, Status


def test_add_task_cleans_title_and_gives_id(service):
    task = service.add_task("  Buy milk  ")

    assert task.id == 1
    assert task.title == "Buy milk"
    assert task.priority is Priority.MEDIUM
    assert task.status is Status.PENDING


def test_add_task_rejects_empty_title(service):
    with pytest.raises(InvalidInput, match="title cannot be empty"):
        service.add_task("   ")

    assert service.list_tasks() == []


@pytest.mark.parametrize("bad_date", ["2027-13-01", "2027-02-30", "tomorrow"])
def test_add_task_rejects_bad_date(service, bad_date):
    with pytest.raises(InvalidInput, match="Invalid date"):
        service.add_task("Buy milk", due=bad_date)


@pytest.mark.parametrize("priority", ["low", "medium", "high"])
def test_add_task_accepts_each_priority(service, priority):
    task = service.add_task("Buy milk", priority=priority)

    assert task.priority.value == priority


def test_complete_task_changes_only_once(service):
    service.add_task("Buy milk")

    task, changed = service.complete_task(1)
    again, changed_again = service.complete_task(1)

    assert task.status is Status.DONE
    assert changed is True
    assert changed_again is False


def test_delete_task_removes_it(service):
    service.add_task("Buy milk")

    removed = service.delete_task(1)

    assert removed.title == "Buy milk"
    assert service.list_tasks() == []


def test_delete_unknown_task_raises(service):
    with pytest.raises(TaskNotFound):
        service.delete_task(99)


def test_rename_task_returns_old_and_new(service):
    service.add_task("Buy milk")

    old_title, task = service.rename_task(1, " Buy bread ")

    assert old_title == "Buy milk"
    assert task.title == "Buy bread"


def test_sort_by_due_puts_tasks_without_date_last(service):
    service.add_task("no date")
    service.add_task("later", due="2027-03-01")
    service.add_task("sooner", due="2027-01-01")

    titles = [t.title for t in service.list_tasks(sort="due")]

    assert titles == ["sooner", "later", "no date"]


def test_sort_by_priority_puts_high_first(service):
    service.add_task("low", priority="low")
    service.add_task("high", priority="high")
    service.add_task("medium")

    titles = [t.title for t in service.list_tasks(sort="priority")]

    assert titles == ["high", "medium", "low"]


@pytest.mark.parametrize(
    ("status", "expected"),
    [("pending", ["second"]), ("done", ["first"]), (None, ["first", "second"])],
)
def test_filter_by_status(service, status, expected):
    service.add_task("first")
    service.add_task("second")
    service.complete_task(1)

    titles = [t.title for t in service.list_tasks(status=status)]

    assert titles == expected
