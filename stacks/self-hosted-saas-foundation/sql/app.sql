-- The sample app: customers ("tenants"), who belongs to them, and their data.
-- Copy this pattern for your own tables: a tenant_id, row-level security, and grants
-- for only the columns people may set. Run it with: docker compose run --rm schema
\set ON_ERROR_STOP on
begin;

-- Helpers the API can't call directly.
create schema app;
grant usage on schema app to authenticated;

create table public.tenants (
  id uuid primary key default gen_random_uuid(),
  name text not null check (length(name) between 1 and 100)
);

-- The only thing that decides who sees what. Never use a token field that users can edit.
create table public.memberships (
  tenant_id uuid not null references public.tenants on delete cascade,
  user_id uuid not null references auth.users on delete cascade,
  role text not null default 'member' check (role in ('admin', 'member')),
  primary key (tenant_id, user_id)
);
create index on public.memberships (user_id);

create table public.projects (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null references public.tenants on delete cascade,
  name text not null,
  created_by uuid default auth.uid() references auth.users on delete set null,
  unique (tenant_id, id)
);

create table public.tasks (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid not null,
  project_id uuid not null,
  title text not null,
  done boolean not null default false,
  -- Both columns together, so a task can't point at another tenant's project.
  foreign key (tenant_id, project_id) references public.projects (tenant_id, id) on delete cascade
);
create index on public.tasks (tenant_id, project_id);

-- These read memberships with the owner's rights; otherwise its own rule would call itself forever.
create function app.is_member(tenant text) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.memberships m where m.tenant_id::text = tenant and m.user_id = auth.uid())
$$;
create function app.is_admin(tenant text) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.memberships m
                 where m.tenant_id::text = tenant and m.user_id = auth.uid() and m.role = 'admin')
$$;
revoke execute on all functions in schema app from public;
grant execute on function app.is_member, app.is_admin to authenticated;

-- The one way to make a new tenant: whoever calls it becomes its admin.
create function public.create_tenant(name text) returns uuid
language plpgsql security definer set search_path = '' as $$
declare new_id uuid;
begin
  insert into public.tenants (name) values (create_tenant.name) returning id into new_id;
  insert into public.memberships (tenant_id, user_id, role) values (new_id, auth.uid(), 'admin');
  return new_id;
end $$;
revoke execute on function public.create_tenant from public, anon;
grant execute on function public.create_tenant to authenticated;

alter table public.tenants enable row level security;
alter table public.memberships enable row level security;
alter table public.projects enable row level security;
alter table public.tasks enable row level security;

-- Visitors who aren't signed in get nothing. tenant_id can be set once, never changed.
grant select on public.tenants, public.memberships, public.projects, public.tasks to authenticated;
grant update (name) on public.tenants to authenticated;
grant insert (tenant_id, user_id, role), update (role), delete on public.memberships to authenticated;
grant insert (tenant_id, name), update (name), delete on public.projects to authenticated;
grant insert (tenant_id, project_id, title, done), update (title, done), delete on public.tasks to authenticated;
grant select, insert, update, delete on public.tenants, public.memberships, public.projects, public.tasks to service_role;

create policy "members see their tenant" on public.tenants for select to authenticated using (app.is_member(id::text));
create policy "admins rename it" on public.tenants for update to authenticated using (app.is_admin(id::text));

create policy "members see each other" on public.memberships for select to authenticated using (app.is_member(tenant_id::text));
create policy "admins add members" on public.memberships for insert to authenticated with check (app.is_admin(tenant_id::text));
create policy "admins change roles" on public.memberships for update to authenticated using (app.is_admin(tenant_id::text));
create policy "admins remove members" on public.memberships for delete to authenticated using (app.is_admin(tenant_id::text));

create policy "members only" on public.projects for all to authenticated
  using (app.is_member(tenant_id::text)) with check (app.is_member(tenant_id::text));
create policy "members only" on public.tasks for all to authenticated
  using (app.is_member(tenant_id::text)) with check (app.is_member(tenant_id::text));

-- Files: the first folder is the tenant id, such as <tenant id>/contract.pdf
insert into storage.buckets (id, name, public) values ('tenant-files', 'tenant-files', false);
create policy "members only" on storage.objects for all to authenticated
  using (bucket_id = 'tenant-files' and app.is_member((storage.foldername(name))[1]))
  with check (bucket_id = 'tenant-files' and app.is_member((storage.foldername(name))[1]));

-- Live updates: one private channel per tenant, named tenant:<tenant id>. Only the database sends.
-- Don't use "Postgres Changes" instead: it can't apply these rules to deleted rows.
create policy "members listen" on realtime.messages for select to authenticated
  using (split_part((select realtime.topic()), ':', 1) = 'tenant' and app.is_member(split_part((select realtime.topic()), ':', 2)));

create function app.announce() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  perform realtime.broadcast_changes('tenant:' || coalesce(new.tenant_id, old.tenant_id)::text,
                                     tg_op, tg_op, tg_table_name, tg_table_schema, new, old);
  return null;
end $$;
revoke execute on function app.announce from public;
create trigger announce after insert or update or delete on public.projects for each row execute function app.announce();
create trigger announce after insert or update or delete on public.tasks for each row execute function app.announce();
commit;
