# Notes: real problems found by the tools

These came from running the tools on the code before this change
(13 ruff errors and 21 mypy errors). Line numbers are from that old version.

## 1. mypy: a "typed" method was really returning anything

```
repository.py:65: error: Returning Any from function declared to return "list[Task]"  [no-any-return]
```

`list()` promised to return tasks, but it returned the result of `_load()`,
which had no return type. mypy could not check anything that came out of it.

**Fix:** `def _load(self) -> builtins.list[Task]:`.
`builtins.list` is needed because the class has its own method called `list`,
so inside the class the plain name `list` means that method.

## 2. ruff B904: the original error was not linked

```
service.py:71: B904 Within an `except` clause, raise exceptions with `raise ... from err`
```

`_check_date` caught a `ValueError` and raised `InvalidInput` without saying
the two are connected. A traceback then looks as if the error handler itself
crashed.

**Fix:** `except ValueError as e:` and `raise InvalidInput(...) from e`.

## 3. mypy: `dict` without saying what is inside

```
models.py:99: error: Missing type arguments for generic type "dict"  [type-arg]
```

`to_dict() -> dict` allows any keys and any values.

**Fix:** `dict[str, Any]`: the keys are text, the values are of mixed types.
