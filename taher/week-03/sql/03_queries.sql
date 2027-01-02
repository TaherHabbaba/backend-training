-- 03_queries.sql: 15 reports on the data from 02_seed.sql.
-- Run as library_app (queries 14 and 15 change data inside a rolled-back block).

-- 1. Which books are there, and who wrote each one?
SELECT b.title, string_agg(a.full_name, ', ' ORDER BY a.full_name) AS authors
FROM books b
JOIN book_authors ba ON ba.book_id = b.id
JOIN authors a ON a.id = ba.author_id
GROUP BY b.id, b.title
ORDER BY b.title;

-- 2. Which books have no available copy right now?
SELECT b.title
FROM books b
WHERE NOT EXISTS (
    SELECT 1
    FROM copies c
    WHERE c.book_id = b.id
      AND NOT EXISTS (
          SELECT 1 FROM loans l WHERE l.copy_id = c.id AND l.returned_at IS NULL
      )
)
ORDER BY b.title;

-- 3a. Which members never borrowed a book? (LEFT JOIN ... IS NULL)
SELECT m.full_name
FROM members m
LEFT JOIN loans l ON l.member_id = m.id
WHERE l.id IS NULL
ORDER BY m.id;

-- 3b. The same question with NOT EXISTS.
SELECT m.full_name
FROM members m
WHERE NOT EXISTS (SELECT 1 FROM loans l WHERE l.member_id = m.id)
ORDER BY m.id;

-- 4. How many loans does each category have, busiest first?
SELECT cat.name, count(l.id) AS loan_count
FROM categories cat
LEFT JOIN books b ON b.category_id = cat.id
LEFT JOIN copies c ON c.book_id = b.id
LEFT JOIN loans l ON l.copy_id = c.id
GROUP BY cat.id, cat.name
ORDER BY loan_count DESC, cat.name;

-- 5. Which categories have more than 5 loans?
SELECT cat.name, count(*) AS loan_count
FROM categories cat
JOIN books b ON b.category_id = cat.id
JOIN copies c ON c.book_id = b.id
JOIN loans l ON l.copy_id = c.id
GROUP BY cat.id, cat.name
HAVING count(*) > 5
ORDER BY loan_count DESC;

-- 6. Which 3 books were borrowed most in the last 30 days?
SELECT b.title, count(*) AS loan_count
FROM loans l
JOIN copies c ON c.id = l.copy_id
JOIN books b ON b.id = c.book_id
WHERE l.start_date >= CURRENT_DATE - 30
GROUP BY b.id, b.title
ORDER BY loan_count DESC, b.title
LIMIT 3;

-- 7. Which loans are overdue now, and by how many days?
SELECT l.id, m.full_name, b.title, l.due_date,
       CURRENT_DATE - l.due_date AS days_late
FROM loans l
JOIN members m ON m.id = l.member_id
JOIN copies c ON c.id = l.copy_id
JOIN books b ON b.id = c.book_id
WHERE l.returned_at IS NULL AND l.due_date < CURRENT_DATE
ORDER BY days_late DESC;

-- 8. Total fines per member, only those above the average member total.
WITH totals AS (
    SELECT m.id, m.full_name, sum(f.amount) AS total
    FROM members m
    JOIN loans l ON l.member_id = m.id
    JOIN fines f ON f.loan_id = l.id
    GROUP BY m.id, m.full_name
)
SELECT full_name, total
FROM totals
WHERE total > (SELECT avg(total) FROM totals)
ORDER BY total DESC;

-- 9. How do members rank by number of loans?
SELECT m.full_name,
       count(l.id) AS loan_count,
       RANK() OVER (ORDER BY count(l.id) DESC) AS position
FROM members m
LEFT JOIN loans l ON l.member_id = m.id
GROUP BY m.id, m.full_name
ORDER BY position, m.full_name;

-- 10. Monthly report: loans, returns on time and late returns.
WITH monthly AS (
    SELECT date_trunc('month', start_date)::date AS month,
           count(*) AS loans,
           count(*) FILTER (WHERE returned_at <= due_date) AS on_time,
           count(*) FILTER (WHERE returned_at > due_date) AS late
    FROM loans
    GROUP BY 1
)
SELECT month, loans, on_time, late FROM monthly ORDER BY month;

-- 11. What is the state of every loan? (CASE)
SELECT id,
       CASE
           WHEN returned_at IS NOT NULL THEN 'returned'
           WHEN due_date < CURRENT_DATE THEN 'overdue'
           ELSE 'open'
       END AS state
FROM loans
ORDER BY id;

-- 12. Unpaid fines per member, showing 0 when there are none. (COALESCE)
SELECT m.full_name,
       COALESCE(sum(f.amount) FILTER (WHERE NOT f.is_paid), 0) AS unpaid
FROM members m
LEFT JOIN loans l ON l.member_id = m.id
LEFT JOIN fines f ON f.loan_id = l.id
GROUP BY m.id, m.full_name
ORDER BY unpaid DESC, m.full_name;

-- 13. What is the latest loan of each member? (DISTINCT ON)
SELECT DISTINCT ON (l.member_id) l.member_id, l.copy_id, l.start_date
FROM loans l
ORDER BY l.member_id, l.start_date DESC, l.id DESC;

-- 14. Mark all fines of member 2 as paid. (UPDATE ... FROM)
BEGIN;
UPDATE fines f
SET is_paid = TRUE
FROM loans l
WHERE l.id = f.loan_id AND l.member_id = 2
RETURNING f.id, f.amount, f.is_paid;
ROLLBACK;  -- remove this line and use COMMIT to keep the change

-- 15. Delete paid fines of loans returned more than 60 days ago. (safe DELETE)
BEGIN;
DELETE FROM fines f
USING loans l
WHERE l.id = f.loan_id
  AND f.is_paid
  AND l.returned_at < CURRENT_DATE - 60
RETURNING f.id, f.amount;
ROLLBACK;  -- look at the returned rows first, then decide
