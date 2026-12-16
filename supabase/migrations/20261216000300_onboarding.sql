begin;
alter table diowed.profiles add column if not exists welcomed_at timestamptz, add column if not exists chess_username text;
create or replace function public.diowed_login(tid bigint, handle text, given_name text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare p diowed.profiles;
begin
 insert into diowed.profiles(telegram_id,username,first_name)
 values(tid,handle,given_name)
 on conflict (telegram_id) do update set
 username=excluded.username, first_name=excluded.first_name, last_seen=now()
 returning * into p;
 return jsonb_build_object('role',coalesce((select role from diowed.roles where telegram_id=tid),'user'),'joined',p.created_at,'welcomed',p.welcomed_at is not null,'chess',p.chess_username);
end;
$$;
create or replace function public.diowed_preferences(tid bigint, choice text, nickname text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare saved text;
begin
 if choice is null or choice not in ('skip','link','unlink') or (choice='link' and (nickname is null or nickname !~ '^[A-Za-z0-9_-]{1,50}$')) then raise exception 'invalid choice'; end if;
 update diowed.profiles set welcomed_at=coalesce(welcomed_at,now()),
 chess_username=case choice when 'link' then lower(nickname) when 'skip' then chess_username else null end
 where telegram_id=tid returning chess_username into strict saved;
 return jsonb_build_object('welcomed',true,'chess',saved);
end;
$$;
revoke all on function public.diowed_preferences(bigint,text,text),public.diowed_login(bigint,text,text) from public,anon,authenticated;
grant execute on function public.diowed_preferences(bigint,text,text),public.diowed_login(bigint,text,text) to service_role;
commit;
