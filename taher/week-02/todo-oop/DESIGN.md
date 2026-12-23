# Design notes: todo-oop

## The layers

```
cli.py  ->  service.py  ->  repository.py (TaskRepository)  <-  JsonTaskRepository
input/       rules           the contract                        tasks.json
output
                 \______________ models.py (Task, Priority, Status) ______________/
```

`errors.py` holds the error classes that the layers raise and `cli.py` prints.

## Why the repository is separate from the service

### Single Responsibility

Each class should have one reason to change.

- `TaskService` changes when a **rule** changes: what counts as a valid title,
  how tasks are filtered or sorted.
- `JsonTaskRepository` changes when **storage** changes: the file format, the
  file location, how read errors are reported.
- `cli.py` changes when the **commands or messages** change.

In the week 1 version all of this lived in one file, and the command functions
loaded the file, checked the input and printed, all in the same place.

### Dependency Inversion

The rules should not depend on storage details. Both depend on an abstraction.

`TaskService` only knows `TaskRepository`, an abstract class with five methods:
`add`, `get`, `list`, `update`, `delete`. It receives the repository from outside:

```python
service = TaskService(JsonTaskRepository(TASKS_FILE))
```

`cli.py` is the only place that chooses the concrete class. As a result:

- `service.py` does not import `json` and never opens a file.
- Storage can be replaced (for example by a database) by writing one new class
  with the same five methods. The service does not change.
- The rules can be tested with a fake in-memory repository, without any file.

## Link to Django

Django separates things in a similar way: models describe the data, the ORM
handles the database, and views handle input and output.

## Trade-off

For a program this small, the layers add more files and more code than one
script needs. They pay off when the storage or the rules start to grow.
