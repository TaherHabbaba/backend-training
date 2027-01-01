# Design

## Layers
`cli.py` -> `TaskService` -> `TaskRepository` <- `JsonTaskRepository`

- `models.py`: `Task`, `Priority`, `Status`.
- `repository.py`: the abstract storage interface.
- `json_repository.py`: JSON storage.
- `service.py`: validation, filtering and sorting.
- `cli.py`: reads arguments and prints results.

## Single Responsibility
Each part has one reason to change. A new file format changes only the repository,
a new sorting rule changes only the service, and a new command option or message
changes mostly the CLI.

## Dependency Inversion
`TaskService` depends on the abstract `TaskRepository`, not on JSON.
`cli.py` creates a `JsonTaskRepository` and passes it to the service.
A database repository (or an in-memory one for tests) can replace it
without changing the service.
