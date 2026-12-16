create schema if not exists diowed;
revoke all on schema diowed from public, anon, authenticated;
create table diowed.profiles (
 telegram_id bigint primary key check (telegram_id>0),
 username text, first_name text not null,
 created_at timestamptz not null default now(), last_seen timestamptz not null default now()
);
create table diowed.roles (
 telegram_id bigint primary key check (telegram_id>0),
 role text not null check (role in ('student','coach','developer'))
);
alter table diowed.profiles enable row level security;
alter table diowed.roles enable row level security;
revoke all on diowed.profiles, diowed.roles from public, anon, authenticated;
create function public.diowed_login(tid bigint, handle text, given_name text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare joined timestamptz;
begin
 insert into diowed.profiles(telegram_id,username,first_name)
 values(tid,handle,given_name)
 on conflict (telegram_id) do update set
 username=excluded.username, first_name=excluded.first_name, last_seen=now()
 returning created_at into joined;
 return jsonb_build_object('role',coalesce((select role from diowed.roles where telegram_id=tid),'user'),'joined',joined);
end;
$$;
revoke all on function public.diowed_login(bigint,text,text) from public, anon, authenticated;
grant execute on function public.diowed_login(bigint,text,text) to service_role;
