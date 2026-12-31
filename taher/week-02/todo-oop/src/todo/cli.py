"""cli.py - input and output only: read the command, call the service, print.

Run `python -m todo --help` for the list of commands.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Optional, Protocol

from .errors import TodoError
from .models import Priority, Status
from .repository import JsonTaskRepository
from .service import TaskService

# tasks.json sits next to this file, unless the TODO_FILE variable says otherwise.
TASKS_FILE = Path(os.environ.get("TODO_FILE", Path(__file__).parent / "tasks.json"))


class Command(Protocol):
    """The shape every cmd_* function has. build_parser stores one per command."""

    def __call__(self, service: TaskService, args: argparse.Namespace) -> None: ...


def cmd_add(service: TaskService, args: argparse.Namespace) -> None:
    task = service.add_task(args.title, args.priority, args.due)
    print(f"Added task #{task.id}: {task.title}")


def cmd_list(service: TaskService, args: argparse.Namespace) -> None:
    tasks = service.list_tasks(args.status, args.sort)
    if not tasks:
        print("No tasks found.")
        return
    for task in tasks:
        print(task)  # uses Task.__str__


def cmd_done(service: TaskService, args: argparse.Namespace) -> None:
    task, changed = service.complete_task(args.id)
    if changed:
        print(f"Marked task #{task.id} as done: {task.title}")
    else:
        print(f"Task #{task.id} is already done.")


def cmd_delete(service: TaskService, args: argparse.Namespace) -> None:
    task = service.delete_task(args.id)
    print(f"Deleted task #{task.id}: {task.title}")


def cmd_edit(service: TaskService, args: argparse.Namespace) -> None:
    old_title, task = service.rename_task(args.id, args.title)
    print(f"Task #{task.id} renamed: '{old_title}' -> '{task.title}'")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="todo", description="A small to-do manager.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="add a new task")
    p_add.add_argument("title", help="what has to be done")
    p_add.add_argument(
        "--priority", choices=[p.value for p in Priority], default="medium"
    )
    p_add.add_argument("--due", help="due date, format YYYY-MM-DD")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="show tasks")
    p_list.add_argument(
        "--status",
        choices=[s.value for s in Status],
        help="only pending or only done tasks",
    )
    p_list.add_argument(
        "--sort", choices=("due", "priority"), help="order by due date or by priority"
    )
    p_list.set_defaults(func=cmd_list)

    p_done = sub.add_parser("done", help="mark a task as done")
    p_done.add_argument("id", type=int, help="id of the task")
    p_done.set_defaults(func=cmd_done)

    p_delete = sub.add_parser("delete", help="delete a task")
    p_delete.add_argument("id", type=int, help="id of the task")
    p_delete.set_defaults(func=cmd_delete)

    p_edit = sub.add_parser("edit", help="change a task's title")
    p_edit.add_argument("id", type=int, help="id of the task")
    p_edit.add_argument("--title", required=True, help="the new title")
    p_edit.set_defaults(func=cmd_edit)

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    # The only place where the pieces are connected together.
    service = TaskService(JsonTaskRepository(TASKS_FILE))
    try:
        command: Command = args.func
        command(service, args)
    except TodoError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Cancelled.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
