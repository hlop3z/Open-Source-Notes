-- Refuse public live channels. The live-update service rebuilds its settings at every
-- start, so a trigger sets this each time. Needs the database's own administrator.
\set ON_ERROR_STOP on
create or replace function _realtime.private_only() returns trigger language plpgsql set search_path = '' as $$
begin
  new.private_only := true;
  return new;
end $$;
create or replace trigger private_only before insert or update on _realtime.tenants
  for each row execute function _realtime.private_only();
update _realtime.tenants set private_only = true;
