# Week 3 notes

## ج3-1: why two database users

- `library_owner` owns the database and runs migrations (create, alter, drop).
- `library_app` is what the running program uses. It can only `SELECT`,
  `INSERT`, `UPDATE` and `DELETE` rows.

The reason is **least privilege**. If the application has a bug, an SQL
injection hole or a leaked password, the attacker gets only what `library_app`
has: they cannot drop a table, change the structure or create new objects.
The powerful password is used only for a short time, during migrations.

### The refusal

Command (connected as `library_app`):

```
library_db=> DROP TABLE books;
```

Answer from PostgreSQL:

```
ERROR:  must be owner of table books
```
