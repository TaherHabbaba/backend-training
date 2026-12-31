"""Tests for JsonTaskRepository. tmp_path is a new empty folder for each test."""

import pytest

from todo.errors import TaskNotFound, TasksFileCorrupt, TasksFileMissing
from todo.models import Status, Task
from todo.repository import JsonTaskRepository


@pytest.fixture
def repository(tmp_path):
    return JsonTaskRepository(tmp_path / "tasks.json")


def test_saved_task_can_be_read_again(repository):
    repository.add(Task(id=0, title="Buy milk", due="2027-01-05"))

    fresh = JsonTaskRepository(repository.path)

    assert fresh.get(1) == Task(id=1, title="Buy milk", due="2027-01-05")


def test_update_and_delete_change_the_file(repository):
    repository.add(Task(id=0, title="first"))
    repository.add(Task(id=0, title="second"))

    repository.update(Task(id=1, title="first", status=Status.DONE))
    repository.delete(2)

    assert repository.list() == [Task(id=1, title="first", status=Status.DONE)]


def test_unknown_id_raises(repository):
    repository.add(Task(id=0, title="Buy milk"))

    with pytest.raises(TaskNotFound):
        repository.get(99)


def test_missing_file_raises(repository):
    with pytest.raises(TasksFileMissing):
        repository.list()


@pytest.mark.parametrize(
    "content",
    [
        "this is not json",
        '{"id": 1}',
        '[{"id": 1}]',
        '[{"id": 1, "title": "a", "priority": "urgent", "due": null, "done": false}]',
    ],
)
def test_corrupted_file_raises_and_is_not_overwritten(repository, content):
    repository.path.write_text(content, encoding="utf-8")

    with pytest.raises(TasksFileCorrupt):
        repository.add(Task(id=0, title="Buy milk"))

    assert repository.path.read_text(encoding="utf-8") == content
