-- 02_seed.sql: test data. Run once on an empty schema, as library_owner.
-- Dates are relative to today, so "overdue" and "last 30 days" always work.
\set ON_ERROR_STOP on
BEGIN;

INSERT INTO categories (name) VALUES
    ('Programming'), ('Databases'), ('Networks'), ('Literature'), ('History');

INSERT INTO authors (full_name) VALUES
    ('Layla Haddad'), ('Omar Saleh'), ('Nour Aziz'), ('Sami Khoury'),
    ('Rana Darwish'), ('Yazan Mansour'), ('Hiba Najjar'), ('Fadi Issa');

-- 20 books, 4 in each category.
INSERT INTO books (title, isbn, category_id, published_year)
SELECT t.title, (9780000000000 + t.n)::text, (t.n - 1) / 4 + 1, 2000 + t.n
FROM unnest(ARRAY[
    'Python Basics', 'Clean Functions', 'Testing in Practice', 'Web Services',
    'SQL Step by Step', 'Indexes Explained', 'Safe Transactions', 'Data Modelling',
    'TCP and IP', 'Routing Guide', 'Home Networks', 'Network Security',
    'The Old City', 'Winter Letters', 'A Quiet River', 'Short Stories',
    'Ancient Trade', 'Maps and Empires', 'Cities of the East', 'Oral History'
]) WITH ORDINALITY AS t(title, n);

-- One author per book, plus a second author for every fifth book.
INSERT INTO book_authors (book_id, author_id)
SELECT id, (id - 1) % 8 + 1 FROM books;
INSERT INTO book_authors (book_id, author_id)
SELECT id, id % 8 + 1 FROM books WHERE id % 5 = 0;

-- Copy ids 1-20: one copy of every book. Ids 21-30: a second copy of books 1-10.
INSERT INTO copies (book_id, barcode)
SELECT n, 'C1-' || n FROM generate_series(1, 20) AS n;
INSERT INTO copies (book_id, barcode)
SELECT n, 'C2-' || n FROM generate_series(1, 10) AS n;

-- 10 members. Members 9 and 10 never borrow.
INSERT INTO members (full_name, email)
SELECT 'Member ' || n, 'member' || n || '@example.com'
FROM generate_series(1, 10) AS n;

-- 20 finished loans.
INSERT INTO loans (copy_id, member_id, start_date, due_date, returned_at)
SELECT n % 12 + 1,
       n % 8 + 1,
       CURRENT_DATE - (90 - n * 3),
       CURRENT_DATE - (90 - n * 3) + 14,
       CURRENT_DATE - (90 - n * 3) + 7 + n % 14
FROM generate_series(1, 20) AS n;

-- 10 open loans; the older ones are overdue.
INSERT INTO loans (copy_id, member_id, start_date, due_date)
SELECT c.copy_id,
       (c.n % 8) + 1,
       CURRENT_DATE - (c.n * 3)::int,
       CURRENT_DATE - (c.n * 3)::int + 14
FROM unnest(ARRAY[1, 21, 11, 12, 13, 2, 3, 4, 25, 14])
     WITH ORDINALITY AS c(copy_id, n);

-- Late returns get a fine of 500.00 per day. Every second one is paid.
INSERT INTO fines (loan_id, amount, is_paid)
SELECT id, (returned_at - due_date) * 500.00, id % 2 = 0
FROM loans
WHERE returned_at > due_date;

COMMIT;
