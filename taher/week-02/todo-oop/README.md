# todo-oop

A small command-line to-do manager. It uses only the Python standard library.

## Set up on a new machine

You need **Python 3.8 or newer**, **git** and an internet connection.

```bash
python3 --version
git --version
```

On Ubuntu or Debian, also install the virtual environment module:

```bash
sudo apt install python3-venv
```

### 1. Get the code

```bash
git clone https://github.com/TaherHabbaba/backend-training.git
cd backend-training/taher/week-02/todo-oop
```

### 2. Create and activate a virtual environment

Linux and macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Your prompt now starts with `(.venv)`.

### 3. Install

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

### 4. Check that it works

```bash
todo add "Buy milk" --priority high --due 2027-01-05
todo list
```

The second command prints `#1 [ ] Buy milk (high, due 2027-01-05)`.

`todo` works from any folder while the virtual environment is active.
In a new terminal, activate it again first (step 2, second line).

### Development tools (optional)

These need Python 3.10 or newer.

```bash
pip install -r requirements-dev.txt
pre-commit install --allow-missing-config
```

Run the checks by hand from this folder:

```bash
ruff check .
black --check .
mypy --strict src/
```

After `pre-commit install`, ruff, black and mypy run before every commit.
The hooks are set in `.pre-commit-config.yaml` at the repository root.
See `NOTES.md` for problems the tools found.

## Tests

With the development tools installed, run from this folder:

```bash
pytest --cov=todo --cov-report=term-missing
```

Last result: 25 tests passed. Coverage: `service.py` 100%, `repository.py` 90%,
total 66%. `cli.py` and `__main__.py` have no tests yet, which lowers the total.

The service tests use `InMemoryTaskRepository` (in `tests/conftest.py`), so they
never touch a file. This works because the service only depends on
`TaskRepository`.

## Commands

| Command | What it does |
|---|---|
| `todo add "title" [--priority low\|medium\|high] [--due YYYY-MM-DD]` | add a task (priority defaults to `medium`) |
| `todo list [--status pending\|done] [--sort due\|priority]` | show tasks, filtered and sorted |
| `todo done <id>` | mark a task as done |
| `todo delete <id>` | delete a task |
| `todo edit <id> --title "new title"` | change a title |

`python -m todo` does the same as `todo`.

## Where tasks are saved

In `src/todo/tasks.json` (ignored by git). To use another file, set `TODO_FILE`:

```bash
TODO_FILE=/tmp/test-tasks.json todo add "Try it"
```

## Errors and exit codes

Problems print `Error: ...` and never crash the program.

| Code | Meaning |
|---|---|
| `0` | success |
| `1` | expected error: missing or corrupted tasks file, unknown id, bad date, empty title |
| `2` | wrong usage, for example `todo done abc` |
| `130` | cancelled with Ctrl+C |

## Layout

```
pyproject.toml            package settings and the `todo` command
requirements.txt          libraries needed to run (none)
requirements-dev.txt      development tools, pinned
src/todo/
    __main__.py           python -m todo
    cli.py                command line input and output
    service.py            rules: checks, filtering, sorting
    repository.py         TaskRepository and JsonTaskRepository
    models.py             Task, Priority, Status
    errors.py             error classes
```

See `DESIGN.md` for why it is split this way.
