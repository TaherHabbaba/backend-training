"""Command line interface: input and output only."""

import argparse
import io
import sys
from datetime import date
from pathlib import Path

from .errors import TodoError
from .json_repository import JsonTaskRepository
from .models import Priority, Status, to_date
from .service import TaskService, clean_title

DATA_FILE = Path.home() / ".todo_tasks.json"
PRIORITIES = [p.value for p in Priority]
STATUSES = [s.value for s in Status]


def parse_date(text: str) -> date:
    try:
        return to_date(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from error


def parse_title(text: str) -> str:
    try:
        return clean_title(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from error


def cmd_add(service: TaskService, args: argparse.Namespace) -> None:
    task = service.add(args.title, Priority(args.priority), args.due)
    print(f"Added task {task.id}")


def cmd_list(service: TaskService, args: argparse.Namespace) -> None:
    status = Status(args.status) if args.status else None
    tasks = service.list(status, args.sort)
    if not tasks:
        print("No tasks found.")
        return
    for task in tasks:
        print(task)


def cmd_done(service: TaskService, args: argparse.Namespace) -> None:
    service.done(args.id)
    print(f"Task {args.id} marked as done")


def cmd_delete(service: TaskService, args: argparse.Namespace) -> None:
    service.delete(args.id)
    print(f"Deleted task {args.id}")


def cmd_edit(service: TaskService, args: argparse.Namespace) -> None:
    priority = Priority(args.priority) if args.priority else None
    service.edit(args.id, args.title, priority, args.due)
    print(f"Updated task {args.id}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage your tasks.")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="add a task")
    add.add_argument("title", type=parse_title)
    add.add_argument("--priority", choices=PRIORITIES, default="medium")
    add.add_argument("--due", type=parse_date)
    add.set_defaults(func=cmd_add)

    show = commands.add_parser("list", help="list tasks")
    show.add_argument("--status", choices=STATUSES)
    show.add_argument("--sort", choices=["due", "priority"])
    show.set_defaults(func=cmd_list)

    for name, func in (("done", cmd_done), ("delete", cmd_delete), ("edit", cmd_edit)):
        sub = commands.add_parser(name, help=f"{name} a task")
        sub.add_argument("id", type=int)
        sub.set_defaults(func=func)
        if name == "edit":
            sub.add_argument("--title", type=parse_title)
            sub.add_argument("--priority", choices=PRIORITIES)
            sub.add_argument("--due", type=parse_date)

    return parser


def main() -> None:
    # avoid crashes when the terminal cannot display some characters
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(errors="replace")
    args = build_parser().parse_args()
    service = TaskService(JsonTaskRepository(DATA_FILE))
    try:
        args.func(service, args)
    except TodoError as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
