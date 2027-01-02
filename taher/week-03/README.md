# Week 3: PostgreSQL library database

PostgreSQL 16 in Docker. Run from `taher/week-03/`.

```bash
cp .env.example .env    # then fill in three passwords
set -a; source .env; set +a
docker run -d --name library-db -e POSTGRES_PASSWORD -p 127.0.0.1:5433:5432 postgres:16-alpine
docker cp sql library-db:/sql
docker exec library-db psql -U postgres -v owner_password="$OWNER_PASSWORD" -v app_password="$APP_PASSWORD" -f /sql/00_setup.sql
```

Open a shell: `docker exec -it library-db psql -U library_app -d library_db`

Useful `psql` commands: `\l` databases, `\c` connect, `\dt` tables,
`\d table` one table, `\du` users, `\x` wide output, `\i file.sql` run a file,
`\q` quit.

## Schema and test data

```bash
docker cp sql/. library-db:/sql
docker exec -e PGPASSWORD="$OWNER_PASSWORD" library-db psql -h localhost -U library_owner -d library_db -f /sql/01_schema.sql -f /sql/02_seed.sql
```

## Queries

```bash
docker exec -i library-db psql -U library_app -d library_db < sql/03_queries.sql
```

## Transactions and diagram

```bash
docker exec -i library-db psql -U library_app -d library_db < sql/04_transactions.sql
```

The two error messages in the output are expected. Experiment results are in
`NOTES.md`; the diagram is in `erd/`.
