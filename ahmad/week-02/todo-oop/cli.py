"""Command line interface: input and output only."""
import argparse
import sys
from pathlib import Path

from errors import TodoError
from json_repository import JsonTaskRepository
from models import Priority, Status, to_date
from service import TaskService, clean_title

DATA_FILE = Path(__file__).with_name("tasks.json")
PRIORITIES = [p.value for p in Priority]
STATUSES = [s.value for s in Status]


def parse_date(text):
    try:
        return to_date(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error))


def parse_title(text):
    try:
        return clean_title(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error))


def cmd_add(service, args):
    task = service.add(args.title, Priority(args.priority), args.due)
    print(f"Added task {task.id}")


def cmd_list(service, args):
    status = Status(args.status) if args.status else None
    tasks = service.list(status, args.sort)
    if not tasks:
        print("No tasks found.")
        return
    for task in tasks:
        print(task)


def cmd_done(service, args):
    service.done(args.id)
    print(f"Task {args.id} marked as done")


def cmd_delete(service, args):
    service.delete(args.id)
    print(f"Deleted task {args.id}")


def cmd_edit(service, args):
    priority = Priority(args.priority) if args.priority else None
    service.edit(args.id, args.title, priority, args.due)
    print(f"Updated task {args.id}")


def build_parser():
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


def main():
    # avoid crashes when the terminal cannot display some characters
    sys.stdout.reconfigure(errors="replace")
    sys.stderr.reconfigure(errors="replace")
    args = build_parser().parse_args()
    service = TaskService(JsonTaskRepository(DATA_FILE))
    try:
        args.func(service, args)
    except TodoError as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
