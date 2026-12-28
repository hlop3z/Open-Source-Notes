-- Lists holes in the rules. An empty answer is good. Run it after every change:
-- docker compose run --rm check
select 'table without row-level security: ' || c.relname as problem
from pg_class c where c.relnamespace = 'public'::regnamespace and c.relkind in ('r', 'p') and not c.relrowsecurity
union all
select 'table visitors can reach without signing in: ' || c.relname
from pg_class c where c.relnamespace = 'public'::regnamespace and c.relkind in ('r', 'p', 'v', 'm')
  and has_any_column_privilege('anon', c.oid, 'select, insert, update')
union all
select 'view that skips the rules (needs security_invoker): ' || c.relname
from pg_class c where c.relnamespace = 'public'::regnamespace and c.relkind = 'v'
  and not coalesce('security_invoker=true' = any(c.reloptions) or 'security_invoker=on' = any(c.reloptions), false)
union all
select 'stored copy of data, which has no rules: ' || c.relname
from pg_class c where c.relnamespace = 'public'::regnamespace and c.relkind = 'm'
  and has_any_column_privilege('authenticated', c.oid, 'select')
union all
select 'function that skips the rules, check it by hand: ' || p.proname
from pg_proc p where p.pronamespace = 'public'::regnamespace and p.prosecdef and p.proname <> 'create_tenant'
  and has_function_privilege('authenticated', p.oid, 'execute')
union all
select 'public file bucket: ' || id from storage.buckets where public
union all
select 'table sent through Postgres Changes: ' || tablename from pg_publication_tables where pubname = 'supabase_realtime'
union all
select 'live updates allow public channels' from _realtime.tenants where not private_only;
