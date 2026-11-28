-- Coupon drop routes: shared check marks for the team.
-- Run once in the Supabase SQL Editor (project used by mountainmikes-southsj.com).
-- Before running, replace PUT-YOUR-PASSCODE-HERE at the bottom with the team passcode.
-- Use something long that is hard to guess (for example three random words and a number).
--
-- What this creates:
--   drop_private.team_secret : the passcode's SHA-256 hash, not reachable through the API.
--   public.drop_team_ok()    : true when the request carries the right passcode (header x-team-code).
--   public.drop_marks        : one row per business marked Done or Avoid, with who marked it.
--   public.drop_assign       : who is assigned to each area.
-- Both tables can only be read or changed by requests that carry the passcode.
-- Nothing here touches the website's existing tables.

create extension if not exists pgcrypto with schema extensions;

create schema if not exists drop_private;
revoke all on schema drop_private from public, anon, authenticated;

create table if not exists drop_private.team_secret (
  id int primary key default 1 check (id = 1),
  code_hash text not null
);
revoke all on drop_private.team_secret from public, anon, authenticated;

create or replace function public.drop_team_ok()
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select exists (
    select 1
    from drop_private.team_secret s
    where s.code_hash = encode(
      extensions.digest(
        coalesce(current_setting('request.headers', true)::json ->> 'x-team-code', ''),
        'sha256'),
      'hex')
  );
$$;
revoke all on function public.drop_team_ok() from public;
grant execute on function public.drop_team_ok() to anon, authenticated;

create table if not exists public.drop_marks (
  list text not null check (char_length(list) <= 20),
  biz_key text not null check (char_length(biz_key) <= 160),
  status text not null check (status in ('done', 'skip')),
  by_name text not null default '' check (char_length(by_name) <= 40),
  updated_at timestamptz not null default now(),
  primary key (list, biz_key)
);

create table if not exists public.drop_assign (
  list text not null check (char_length(list) <= 20),
  area int not null check (area between 1 and 20),
  assignee text not null default '' check (char_length(assignee) <= 40),
  updated_at timestamptz not null default now(),
  primary key (list, area)
);

alter table public.drop_marks enable row level security;
alter table public.drop_assign enable row level security;

revoke all on public.drop_marks, public.drop_assign from public, anon, authenticated;
grant select, insert, update, delete on public.drop_marks, public.drop_assign to anon;

drop policy if exists drop_marks_team on public.drop_marks;
create policy drop_marks_team on public.drop_marks
  for all to anon
  using (public.drop_team_ok())
  with check (public.drop_team_ok());

drop policy if exists drop_assign_team on public.drop_assign;
create policy drop_assign_team on public.drop_assign
  for all to anon
  using (public.drop_team_ok())
  with check (public.drop_team_ok());

-- Set (or change) the team passcode. Run just this statement again later to change it.
insert into drop_private.team_secret (id, code_hash)
values (1, encode(extensions.digest('PUT-YOUR-PASSCODE-HERE', 'sha256'), 'hex'))
on conflict (id) do update set code_hash = excluded.code_hash;
