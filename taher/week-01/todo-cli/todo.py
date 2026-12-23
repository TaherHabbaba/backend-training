"""todo.py - a small command-line to-do manager. Tasks are saved in tasks.json.

Run `python3 todo.py --help` for the list of commands.
"""
import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

# tasks.json sits next to this script. Set the TODO_FILE environment variable
# to use a different file (handy for testing without touching your real tasks).
TASKS_FILE = Path(os.environ.get("TODO_FILE", Path(__file__).parent / "tasks.json"))

PRIORITIES = ("low", "medium", "high")


# ---------------------------------------------------------------- errors

class TodoError(Exception):
    """Base class for every error we expect and explain to the user."""


class TasksFileMissing(TodoError):
    """tasks.json does not exist yet."""


class TasksFileCorrupt(TodoError):
    """tasks.json exists but is not valid JSON (or not a list)."""


class InvalidInput(TodoError):
    """The user typed something we cannot accept (bad date, empty title, ...)."""


class TaskNotFound(TodoError):
    """There is no task with the id the user gave."""


# ---------------------------------------------------------------- storage

def validate_task(task, position):
    """Make sure one entry of tasks.json has the shape we expect.

    `position` is the entry number (starting at 1), used in the error message.
    """
    where = f"tasks.json is corrupted (entry {position})"
    if not isinstance(task, dict):
        raise TasksFileCorrupt(f"{where}: expected an object, got {type(task).__name__}.")

    missing = [key for key in ("id", "title", "priority", "due", "done") if key not in task]
    if missing:
        raise TasksFileCorrupt(f"{where}: missing {', '.join(missing)}.")

    if type(task["id"]) is not int:
        raise TasksFileCorrupt(f"{where}: id must be a whole number.")
    if not isinstance(task["title"], str):
        raise TasksFileCorrupt(f"{where}: title must be text.")
    if task["priority"] not in PRIORITIES:
        raise TasksFileCorrupt(f"{where}: priority must be one of {', '.join(PRIORITIES)}.")
    if task["due"] is not None:
        if not isinstance(task["due"], str):
            raise TasksFileCorrupt(f"{where}: due must be a date written YYYY-MM-DD or null.")
        try:
            parse_date(task["due"])
        except InvalidInput:
            raise TasksFileCorrupt(f"{where}: due '{task['due']}' is not a valid date.")
    if not isinstance(task["done"], bool):
        raise TasksFileCorrupt(f"{where}: done must be true or false.")


def load_tasks(path=None):
    """Return the list of tasks stored in the file."""
    path = path or TASKS_FILE
    try:
        with open(path, encoding="utf-8") as f:
            tasks = json.load(f)
    except FileNotFoundError:
        raise TasksFileMissing("No tasks file yet. Add a task first.")
    except json.JSONDecodeError as e:
        raise TasksFileCorrupt(f"tasks.json is corrupted: {e}") from e
    except UnicodeDecodeError as e:
        raise TasksFileCorrupt("tasks.json is corrupted: it is not a text file.") from e
    except OSError as e:                       # permission denied, path is a folder, ...
        raise TodoError(f"Cannot read tasks.json: {e.strerror}.") from e

    if not isinstance(tasks, list):
        raise TasksFileCorrupt("tasks.json is corrupted: expected a list of tasks.")
    for position, task in enumerate(tasks, start=1):
        validate_task(task, position)

    ids = [task["id"] for task in tasks]
    if len(ids) != len(set(ids)):
        raise TasksFileCorrupt("tasks.json is corrupted: two tasks share the same id.")
    return tasks


def save_tasks(tasks, path=None):
    """Write the list of tasks to the file."""
    path = path or TASKS_FILE
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=2, ensure_ascii=False)
    except OSError as e:
        raise TodoError(f"Cannot write tasks.json: {e.strerror}.") from e


# ---------------------------------------------------------------- helpers

def parse_date(text):
    """Check that text is a real date written YYYY-MM-DD and return it unchanged."""
    try:
        datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        raise InvalidInput(
            f"Invalid date '{text}'. Use the format YYYY-MM-DD, for example 2027-01-05."
        )
    return text


def next_id(tasks):
    """Ids are numbers that never repeat: the biggest existing id plus one."""
    return max((t["id"] for t in tasks), default=0) + 1


def find_task(tasks, task_id):
    """Return the task with this id, or raise TaskNotFound."""
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise TaskNotFound(f"No task with id {task_id}.")


# ---------------------------------------------------------------- commands

def cmd_add(args):
    title = args.title.strip()
    if not title:
        raise InvalidInput("The title cannot be empty.")
    due = parse_date(args.due) if args.due else None

    try:
        tasks = load_tasks()
    except TasksFileMissing:
        tasks = []          # first task ever: start with an empty list
    # a corrupted file is NOT caught here: we must never overwrite it silently

    task = {
        "id": next_id(tasks),
        "title": title,
        "priority": args.priority,
        "due": due,
        "done": False,
    }
    tasks.append(task)
    save_tasks(tasks)
    print(f"Added task #{task['id']}: {task['title']}")


def cmd_done(args):
    tasks = load_tasks()
    task = find_task(tasks, args.id)
    if task["done"]:
        print(f"Task #{task['id']} is already done.")
        return
    task["done"] = True
    save_tasks(tasks)
    print(f"Marked task #{task['id']} as done: {task['title']}")


def cmd_delete(args):
    tasks = load_tasks()
    task = find_task(tasks, args.id)
    tasks.remove(task)
    save_tasks(tasks)
    print(f"Deleted task #{task['id']}: {task['title']}")


def cmd_edit(args):
    title = args.title.strip()
    if not title:
        raise InvalidInput("The title cannot be empty.")
    tasks = load_tasks()
    task = find_task(tasks, args.id)
    old_title = task["title"]
    task["title"] = title
    save_tasks(tasks)
    print(f"Task #{task['id']} renamed: '{old_title}' -> '{title}'")


def format_task(task):
    """One line per task, for example:  #2 [ ] Buy milk (high, due 2027-01-05)"""
    box = "[x]" if task["done"] else "[ ]"
    due = f"due {task['due']}" if task["due"] else "no due date"
    return f"#{task['id']} {box} {task['title']} ({task['priority']}, {due})"


def cmd_list(args):
    tasks = load_tasks()                      # a missing file is an error here

    if args.status == "pending":
        tasks = [t for t in tasks if not t["done"]]
    elif args.status == "done":
        tasks = [t for t in tasks if t["done"]]

    if args.sort == "due":
        # earliest date first; tasks with no due date go last
        tasks = sorted(tasks, key=lambda t: (t["due"] is None, t["due"] or ""))
    elif args.sort == "priority":
        # high first, then medium, then low
        tasks = sorted(tasks, key=lambda t: PRIORITIES.index(t["priority"]), reverse=True)

    if not tasks:
        print("No tasks found.")
        return
    for task in tasks:
        print(format_task(task))


# ---------------------------------------------------------------- command line

def build_parser():
    parser = argparse.ArgumentParser(prog="todo", description="A small to-do manager.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="add a new task")
    p_add.add_argument("title", help="what has to be done")
    p_add.add_argument("--priority", choices=PRIORITIES, default="medium")
    p_add.add_argument("--due", help="due date, format YYYY-MM-DD")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="show tasks")
    p_list.add_argument("--status", choices=("pending", "done"), help="only pending or only done tasks")
    p_list.add_argument("--sort", choices=("due", "priority"), help="order by due date or by priority")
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


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        args.func(args)
    except TodoError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:                   # the user pressed Ctrl+C
        print("Cancelled.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
