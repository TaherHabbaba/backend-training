# Library (Django)

Needs the PostgreSQL database from `taher/week-03` (see its README).

## Set up

```bash
cd taher/week-04/library
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env     # then fill it in
```

Make a secret key with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

## Two database users

| Variable | User | Used for |
|---|---|---|
| `DATABASE_URL` | `library_app` | the running site: read and write rows |
| `OWNER_DATABASE_URL` | `library_owner` | migrations: create and change tables |

`DB_ROLE=owner` switches to the owner for one command:

```bash
DB_ROLE=owner python manage.py migrate
python manage.py runserver
```

## Test data

On an empty database:

```bash
DB_ROLE=owner python manage.py seed_library
```

## Admin

```bash
DB_ROLE=owner python manage.py createsuperuser
DB_ROLE=owner python manage.py setup_librarian   # needs LIBRARIAN_PASSWORD in .env
python manage.py runserver
```

Open http://127.0.0.1:8000/admin/. The user `librarian` can add and change
loans (and search copies and members), and cannot delete anything or edit books.

## ORM queries and loan pages

- `circulation/queries.py`: the week 3 reports written with the ORM.
- `/loans/naive/` and `/loans/`: the same page without and with
  `select_related` / `prefetch_related` (log in as staff first).
- The debug toolbar appears only when `DEBUG=True`.
