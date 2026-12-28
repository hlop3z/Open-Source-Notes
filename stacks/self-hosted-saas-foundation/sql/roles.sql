-- Runs once, when the database is first created. From Supabase's own self-hosting
-- files (Apache-2.0): volumes/db/roles.sql
\set pgpass `echo "$POSTGRES_PASSWORD"`
alter user authenticator with password :'pgpass';
alter user supabase_auth_admin with password :'pgpass';
alter user supabase_storage_admin with password :'pgpass';
