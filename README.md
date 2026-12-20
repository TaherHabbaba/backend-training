# backend-training

Training repository for Taher and Ahmad (backend / Python / Django / PostgreSQL).

## Structure

```
backend-training/
├── taher/
│   └── week-NN/        # Taher's work, one folder per week (e.g. week-01/placement)
├── ahmad/
│   └── week-NN/        # Ahmad's work, same layout
├── shared/
│   └── conflict.md     # used for the deliberate merge-conflict exercise
└── .github/
    └── pull_request_template.md
```

## Workflow

- `main` is protected: no direct pushes, every change goes through a pull request with **1 approving review**.
- One branch per task, named `<name>/<task>`, e.g. `taher/c1-3-git`.
- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`.
- Open a pull request, fill in the template, ask the other person to review.
