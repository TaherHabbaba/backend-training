-- 04_transactions.sql: "borrow a copy" as one transaction. Run as library_app.
-- Change the numbers here to borrow another copy or for another member.
\set copy_id 5
\set member_id 9

-- 1. The normal case: lock, check, insert, commit.
BEGIN;
-- FOR UPDATE makes anyone else who wants this copy wait until we finish.
SELECT id, barcode FROM copies WHERE id = :copy_id FOR UPDATE;
-- The check and the insert are one statement: no loan is added if one is open.
INSERT INTO loans (copy_id, member_id, due_date)
SELECT :copy_id, :member_id, CURRENT_DATE + 14
WHERE NOT EXISTS (
    SELECT 1 FROM loans WHERE copy_id = :copy_id AND returned_at IS NULL
)
RETURNING id, copy_id, member_id, due_date;
COMMIT;

-- 2. Failure: the same copy again. The database refuses, and we roll back.
BEGIN;
INSERT INTO loans (copy_id, member_id, due_date)
VALUES (:copy_id, :member_id, CURRENT_DATE + 14);
ROLLBACK;

-- 3. SAVEPOINT: undo one failed step and keep the rest of the transaction.
BEGIN;
INSERT INTO loans (copy_id, member_id, due_date)
VALUES (6, :member_id, CURRENT_DATE + 14);
SAVEPOINT second_book;
INSERT INTO loans (copy_id, member_id, due_date)
VALUES (:copy_id, :member_id, CURRENT_DATE + 14);  -- fails: already borrowed
ROLLBACK TO SAVEPOINT second_book;
COMMIT;  -- copy 6 is still borrowed

-- Give both copies back so this file can be run again.
UPDATE loans SET returned_at = CURRENT_DATE
WHERE member_id = :member_id AND returned_at IS NULL;
