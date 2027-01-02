-- 01_schema.sql: tables, constraints and indexes. Run as library_owner.
\set ON_ERROR_STOP on
BEGIN;

CREATE TABLE authors (
    id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name TEXT NOT NULL
);

CREATE TABLE categories (
    id   BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE books (
    id             BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title          TEXT NOT NULL,
    isbn           VARCHAR(13) NOT NULL UNIQUE CHECK (isbn ~ '^[0-9]{13}$'),
    -- RESTRICT: a category that still has books cannot be deleted.
    category_id    BIGINT NOT NULL REFERENCES categories (id) ON DELETE RESTRICT,
    published_year INTEGER CHECK (published_year BETWEEN 1450 AND 2100)
);

CREATE TABLE book_authors (
    -- CASCADE: a link has no meaning once its book is gone.
    book_id   BIGINT NOT NULL REFERENCES books (id) ON DELETE CASCADE,
    -- RESTRICT: do not lose an author who still has books.
    author_id BIGINT NOT NULL REFERENCES authors (id) ON DELETE RESTRICT,
    PRIMARY KEY (book_id, author_id)
);

CREATE TABLE copies (
    id      BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    -- RESTRICT: physical copies must be removed on purpose, not as a side effect.
    book_id BIGINT NOT NULL REFERENCES books (id) ON DELETE RESTRICT,
    barcode TEXT NOT NULL UNIQUE
);

CREATE TABLE members (
    id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name TEXT NOT NULL,
    email     TEXT NOT NULL UNIQUE,
    joined_on DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE TABLE loans (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    -- RESTRICT on both: loan history must never disappear silently.
    copy_id     BIGINT NOT NULL REFERENCES copies (id) ON DELETE RESTRICT,
    member_id   BIGINT NOT NULL REFERENCES members (id) ON DELETE RESTRICT,
    start_date  DATE NOT NULL DEFAULT CURRENT_DATE,
    due_date    DATE NOT NULL,
    returned_at DATE,
    CHECK (due_date > start_date),
    CHECK (returned_at IS NULL OR returned_at >= start_date)
);

CREATE TABLE fines (
    id      BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    -- RESTRICT: money records are kept. UNIQUE: one fine per loan.
    loan_id BIGINT NOT NULL UNIQUE REFERENCES loans (id) ON DELETE RESTRICT,
    -- NUMERIC, not FLOAT: FLOAT stores money approximately
    -- (0.1 + 0.2 is not exactly 0.3). NUMERIC is exact.
    amount  NUMERIC(12, 2) NOT NULL CHECK (amount > 0),
    is_paid BOOLEAN NOT NULL DEFAULT FALSE
);

-- A copy can have only one open loan. The database itself enforces this.
CREATE UNIQUE INDEX loans_one_open_per_copy ON loans (copy_id)
    WHERE returned_at IS NULL;

-- Searching books by title.
CREATE INDEX books_title_idx ON books (title);
-- Joining books to their category.
CREATE INDEX books_category_idx ON books (category_id);
-- Finding all books of one author (the primary key starts with book_id).
CREATE INDEX book_authors_author_idx ON book_authors (author_id);
-- Finding the copies of a book.
CREATE INDEX copies_book_idx ON copies (book_id);
-- Searching members by name.
CREATE INDEX members_name_idx ON members (full_name);
-- A member's loan history.
CREATE INDEX loans_member_idx ON loans (member_id);
-- The history of one copy (the partial index above only covers open loans).
CREATE INDEX loans_copy_idx ON loans (copy_id);
-- Reports by period ("the last 30 days").
CREATE INDEX loans_start_idx ON loans (start_date);
-- The overdue report looks only at open loans, ordered by due date.
CREATE INDEX loans_open_due_idx ON loans (due_date) WHERE returned_at IS NULL;

COMMIT;
