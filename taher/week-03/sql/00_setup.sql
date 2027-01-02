-- 00_setup.sql: creates the database and the two users from nothing.
-- Run as the postgres superuser. Passwords are passed in, never written here:
--   psql -U postgres -v owner_password=... -v app_password=... -f 00_setup.sql

-- Stop at the first error instead of carrying on half-built.
\set ON_ERROR_STOP on
-- The owner: creates and changes tables (used for migrations).
CREATE ROLE library_owner LOGIN PASSWORD :'owner_password';
-- The application: only reads and writes rows.
CREATE ROLE library_app LOGIN PASSWORD :'app_password';
-- The database belongs to the owner.
CREATE DATABASE library_db OWNER library_owner;
-- Nobody may connect just because they have an account on this server.
REVOKE ALL ON DATABASE library_db FROM PUBLIC;
-- The application may connect.
GRANT CONNECT ON DATABASE library_db TO library_app;
-- Switch into the new database; the rest applies inside it.
\c library_db
-- Ordinary users must not create objects in the public schema.
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
-- The application may look inside the schema.
GRANT USAGE ON SCHEMA public TO library_app;
-- Every table the owner creates later gives the application row access only.
ALTER DEFAULT PRIVILEGES FOR ROLE library_owner IN SCHEMA public
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO library_app;
