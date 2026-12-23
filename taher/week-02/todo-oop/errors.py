"""errors.py - every error we expect and explain to the user."""


class TodoError(Exception):
    """Base class. cli.py catches this one and prints a message."""


class TasksFileMissing(TodoError):
    """tasks.json does not exist yet."""


class TasksFileCorrupt(TodoError):
    """tasks.json exists but its content is not valid."""


class InvalidInput(TodoError):
    """The user typed something we cannot accept."""


class TaskNotFound(TodoError):
    """There is no task with the id the user gave."""
