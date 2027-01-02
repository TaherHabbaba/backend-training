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

## ج3-4: concurrency and isolation experiments

Two `psql` sessions (window A and window B) connected as `library_app`.
B starts one second after A. The output below is copied from those sessions.

### Both insert a loan for the same copy, without a lock

```
--- window A
BEGIN;
INSERT INTO loans (copy_id, member_id, due_date) VALUES (7, 10, CURRENT_DATE + 14);
SELECT pg_sleep(4);

COMMIT;
--- window B
BEGIN;
\timing on
INSERT INTO loans (copy_id, member_id, due_date) VALUES (7, 10, CURRENT_DATE + 14);
ERROR:  duplicate key value violates unique constraint "loans_one_open_per_copy"
DETAIL:  Key (copy_id)=(7) already exists.
Time: 3021.373 ms (00:03.021)
COMMIT;
Time: 0.127 ms
```

B waited about 3 seconds and then failed. What prevented the double loan is the
partial unique index `loans_one_open_per_copy`: B had to wait to see whether A
would commit, and when A did, B got a duplicate key error.

### The same with `SELECT ... FOR UPDATE`

```
--- window A
BEGIN;
SELECT id FROM copies WHERE id = 7 FOR UPDATE;
 id 
----
  7
(1 row)

SELECT pg_sleep(4);

INSERT INTO loans (copy_id, member_id, due_date) VALUES (7, 10, CURRENT_DATE + 14);
COMMIT;
--- window B
BEGIN;
\timing on
SELECT id FROM copies WHERE id = 7 FOR UPDATE;
 id 
----
  7
(1 row)

Time: 3020.214 ms (00:03.020)
SELECT count(*) AS open_loans FROM loans WHERE copy_id = 7 AND returned_at IS NULL;
 open_loans 
------------
          1
(1 row)

Time: 2.100 ms
COMMIT;
Time: 0.580 ms
```

B stopped at the `SELECT ... FOR UPDATE` (about 3 seconds) until A committed.
It then saw 1 open loan, so the program can say "already borrowed" politely
instead of getting an error.

### READ COMMITTED: a non-repeatable read

```
--- window A
BEGIN ISOLATION LEVEL READ COMMITTED;
SELECT count(*) AS first_read FROM loans WHERE member_id = 10;
 first_read 
------------
          0
(1 row)

SELECT pg_sleep(4);

SELECT count(*) AS second_read FROM loans WHERE member_id = 10;
 second_read 
-------------
           1
(1 row)

COMMIT;
--- window B
INSERT INTO loans (copy_id, member_id, due_date) VALUES (7, 10, CURRENT_DATE + 14);
```

The same query in the same transaction gave 0 and then 1.

### REPEATABLE READ: it disappears

```
--- window A
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT count(*) AS first_read FROM loans WHERE member_id = 10;
 first_read 
------------
          0
(1 row)

SELECT pg_sleep(4);

SELECT count(*) AS second_read FROM loans WHERE member_id = 10;
 second_read 
-------------
           0
(1 row)

COMMIT;
--- window B
INSERT INTO loans (copy_id, member_id, due_date) VALUES (7, 10, CURRENT_DATE + 14);
```

Both reads gave 0: the transaction keeps the snapshot it took at its first query.

## Diagram

![Library ERD](erd/library.jpg)

Source: `erd/library.mmd` (Mermaid). It matches `sql/01_schema.sql`.
