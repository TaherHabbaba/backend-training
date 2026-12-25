"""Simple command line task manager that stores tasks in tasks.json."""
import argparse
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

DATA_FILE = Path(__file__).with_name("tasks.json")
PRIORITIES = ["low", "medium", "high"]
STATUSES = ["pending", "done"]


class TodoError(Exception):
    """An expected error that is shown to the user."""


# ---------- validation ----------

def parse_date(text):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        raise argparse.ArgumentTypeError(f"invalid date '{text}', use YYYY-MM-DD")
    try:
        date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"date '{text}' does not exist")
    return text


def parse_title(text):
    text = text.strip()
    if not text:
        raise argparse.ArgumentTypeError("title cannot be empty")
    return text


def is_valid_task(task):
    if not isinstance(task, dict):
        return False
    if type(task.get("id")) is not int or task["id"] < 1:
        return False
    if not isinstance(task.get("title"), str):
        return False
    if task.get("priority") not in PRIORITIES or task.get("status") not in STATUSES:
        return False
    due = task.get("due")
    if due is None:
        return True
    if not isinstance(due, str):
        return False
    try:
        parse_date(due)
    except argparse.ArgumentTypeError:
        return False
    return True


# ---------- storage ----------

def load_tasks():
    try:
        with open(DATA_FILE, encoding="utf-8") as file:
            tasks = json.load(file)
    except FileNotFoundError:
        return []  # first run: no tasks yet
    except (ValueError, RecursionError):
        raise TodoError(f"{DATA_FILE.name} is corrupted (invalid JSON). Fix or delete it.")
    except OSError as error:
        raise TodoError(f"cannot read {DATA_FILE.name}: {error}")

    if not isinstance(tasks, list) or not all(is_valid_task(t) for t in tasks):
        raise TodoError(f"{DATA_FILE.name} is corrupted (unexpected data). Fix or delete it.")
    if len({t["id"] for t in tasks}) != len(tasks):
        raise TodoError(f"{DATA_FILE.name} is corrupted (duplicate ids).")
    return tasks


def save_tasks(tasks):
    temp_file = DATA_FILE.with_suffix(".tmp")
    try:
        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(tasks, file, ensure_ascii=False, indent=2)
        os.replace(temp_file, DATA_FILE)  # never leaves a half written file
    except (OSError, ValueError) as error:
        raise TodoError(f"cannot save {DATA_FILE.name}: {error}")


def find_task(tasks, task_id):
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise TodoError(f"no task with id {task_id}")


# ---------- commands ----------

def cmd_add(args):
    tasks = load_tasks()
    new_id = max((t["id"] for t in tasks), default=0) + 1
    tasks.append({"id": new_id, "title": args.title, "priority": args.priority,
                  "due": args.due, "status": "pending"})
    save_tasks(tasks)
    print(f"Added task {new_id}")


def cmd_list(args):
    tasks = load_tasks()
    if args.status:
        tasks = [t for t in tasks if t["status"] == args.status]
    if args.sort == "due":
        # tasks without a due date go last
        tasks.sort(key=lambda t: (t["due"] is None, t["due"] or ""))
    elif args.sort == "priority":
        tasks.sort(key=lambda t: PRIORITIES.index(t["priority"]), reverse=True)

    if not tasks:
        print("No tasks found.")
        return
    for t in tasks:
        print(f"{t['id']}. [{t['status']}] {t['title']} "
              f"(priority: {t['priority']}, due: {t['due'] or '-'})")


def cmd_done(args):
    tasks = load_tasks()
    find_task(tasks, args.id)["status"] = "done"
    save_tasks(tasks)
    print(f"Task {args.id} marked as done")


def cmd_delete(args):
    tasks = load_tasks()
    tasks.remove(find_task(tasks, args.id))
    save_tasks(tasks)
    print(f"Deleted task {args.id}")


def cmd_edit(args):
    changes = {key: value for key in ("title", "priority", "due")
               if (value := getattr(args, key)) is not None}
    if not changes:
        raise TodoError("nothing to edit, use --title, --priority or --due")
    tasks = load_tasks()
    find_task(tasks, args.id).update(changes)
    save_tasks(tasks)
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
    try:
        args.func(args)
    except TodoError as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
