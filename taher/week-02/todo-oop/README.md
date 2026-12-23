# todo-oop

A small command-line to-do manager written in plain Python. No external libraries.
Tasks are saved in a `tasks.json` file next to `cli.py`.

## Layout

| File | Job |
|---|---|
| `models.py` | `Task`, `Priority`, `Status` |
| `repository.py` | `TaskRepository` (abstract) and `JsonTaskRepository` |
| `service.py` | rules: input checks, filtering, sorting |
| `cli.py` | command line input and output |
| `errors.py` | the error classes |

## Requirements

- Python 3.8 or newer (developed on 3.12)

## Run it

From this folder:

```bash
python3 cli.py --help
python3 cli.py add "Buy milk" --priority high --due 2027-01-05
python3 cli.py list
```

## Commands

| Command | What it does |
|---|---|
| `add "title" [--priority low\|medium\|high] [--due YYYY-MM-DD]` | add a task (priority defaults to `medium`) |
| `list [--status pending\|done] [--sort due\|priority]` | show tasks, optionally filtered and sorted |
| `done <id>` | mark a task as done |
| `delete <id>` | delete a task |
| `edit <id> --title "new title"` | change a task's title |

Sorting notes:
- `--sort due`: earliest date first; tasks with no due date come last.
- `--sort priority`: high, then medium, then low.
- Without `--sort`, tasks are shown in id order. Ids are never reused.

## Examples

```
$ python3 cli.py add "Buy milk" --priority high --due 2027-01-05
Added task #1: Buy milk
$ python3 cli.py add "Write report" --priority low --due 2027-03-01
Added task #2: Write report
$ python3 cli.py add "Call mom"
Added task #3: Call mom
$ python3 cli.py done 1
Marked task #1 as done: Buy milk
$ python3 cli.py list
#1 [x] Buy milk (high, due 2027-01-05)
#2 [ ] Write report (low, due 2027-03-01)
#3 [ ] Call mom (medium, no due date)
$ python3 cli.py list --status pending --sort due
#2 [ ] Write report (low, due 2027-03-01)
#3 [ ] Call mom (medium, no due date)
$ python3 cli.py list --sort priority
#1 [x] Buy milk (high, due 2027-01-05)
#3 [ ] Call mom (medium, no due date)
#2 [ ] Write report (low, due 2027-03-01)
$ python3 cli.py edit 3 --title "Call grandma"
Task #3 renamed: 'Call mom' -> 'Call grandma'
$ python3 cli.py delete 2
Deleted task #2: Write report
```

## Error handling

The program never crashes on bad input. Every problem prints a clear message
(`Error: ...`) on stderr and exits with a non-zero code.

```
$ python3 cli.py done 99
Error: No task with id 99.
$ python3 cli.py add "Oops" --due 2027-13-45
Error: Invalid date '2027-13-45'. Use the format YYYY-MM-DD, for example 2027-01-05.
```

| Problem | Message (short) |
|---|---|
| `tasks.json` does not exist (`list`, `done`, `delete`, `edit`) | `No tasks file yet. Add a task first.` (`add` creates the file) |
| `tasks.json` is not valid JSON, or not a list | `tasks.json is corrupted: ...` |
| a task inside the file is broken (missing field, wrong type, bad priority or date, duplicate id) | `tasks.json is corrupted (entry N): ...` |
| unknown id | `No task with id N.` |
| date in the wrong format or not a real date | `Invalid date '...'. Use the format YYYY-MM-DD ...` |
| empty title | `The title cannot be empty.` |
| file cannot be read or written | `Cannot read/write tasks.json: Permission denied.` |

A corrupted file is never overwritten: the command stops and leaves it as it is,
so you can fix it by hand.

### Exit codes

| Code | Meaning |
|---|---|
| `0` | success |
| `1` | an expected error (see the table above) |
| `2` | wrong command-line usage (unknown option, missing argument, `done abc`, ...) |
| `130` | cancelled with Ctrl+C |

## Data format

`tasks.json` is a list of objects:

```json
[
  {
    "id": 1,
    "title": "Buy milk",
    "priority": "high",
    "due": "2027-01-05",
    "done": false
  }
]
```

## Use a different data file

Set the `TODO_FILE` environment variable to keep tasks somewhere else, for example
when testing without touching your real tasks:

```bash
TODO_FILE=/tmp/test-tasks.json python3 cli.py add "Try it"
```
