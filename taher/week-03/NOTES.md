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

## ج3-3: EXPLAIN ANALYZE before and after indexes

With only 30 loans PostgreSQL reads the whole table whatever indexes exist, so
the difference was measured on a temporary copy of the database with about
20,000 books and 200,000 loans.

| Query | Without the indexes | With the indexes |
|---|---|---|
| 2 (no available copy) | 29.8 ms, `Seq Scan on loans`, 200,020 rows thrown away | 12.4 ms, `Index Scan using loans_open_due_idx` |
| 7 (overdue loans) | 14.0 ms, `Parallel Seq Scan on loans` | 0.15 ms, `Index Scan using loans_open_due_idx` |

The index that mattered is the **partial** one: it holds only open loans (10
rows here), so PostgreSQL does not read the 200,000 returned ones. Query 2
still reads all books and copies, because its answer depends on every one of
them, so it gains less than query 7.
