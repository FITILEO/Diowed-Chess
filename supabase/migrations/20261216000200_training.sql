begin;
create table if not exists diowed.training (
 telegram_id bigint primary key references diowed.profiles(telegram_id) on delete cascade,
 state jsonb not null default '{"solved":{},"pending":{},"devices":{},"dates":{},"active":null,"stamp":0}',
 updated_at timestamptz not null default now()
);
alter table diowed.training enable row level security;
revoke all on diowed.training from public, anon, authenticated;

-- Only the server can call this function. Its tid comes from verified Telegram data.
create or replace function public.diowed_sync(tid bigint, patch jsonb)
returns jsonb language plpgsql security definer set search_path='' as $$
declare
 s jsonb; wins jsonb; missed jsonb; devices jsonb; dates jsonb;
 d text; previous jsonb; current_item jsonb; incoming jsonb; stamp bigint;
begin
 insert into diowed.training(telegram_id) values(tid) on conflict do nothing;
 select state into strict s from diowed.training where telegram_id=tid for update;
 if patch is null or patch='{}'::jsonb then return s; end if;
 d:=patch->>'device';
 devices:=s->'devices';
 previous:=devices->d;
 if coalesce((previous->>'rev')::bigint,-1)>=(patch->>'rev')::bigint then return s; end if;
 devices:=devices||jsonb_build_object(d,jsonb_build_object('rev',patch->'rev','moves',patch->'moves','correct',patch->'correct'));
 wins:=(s->'solved')||(patch->'solved');
 dates:=(s->'dates')||(patch->'dates');
 missed:=(s->'pending')||(patch->'pending');
 current_item:=s->'active';
 incoming:=patch->'active';
 stamp:=(s->>'stamp')::bigint;
 if (patch->>'stamp')::bigint>stamp then
   if current_item->>'id' is not null and incoming->>'id' is distinct from current_item->>'id' then
     missed:=missed||jsonb_build_object(current_item->>'id',current_item||'{"ply":0}'::jsonb);
   end if;
   current_item:=incoming;
   stamp:=(patch->>'stamp')::bigint;
 elsif incoming->>'id' is not null and incoming->>'id' is distinct from current_item->>'id' then
   missed:=missed||jsonb_build_object(incoming->>'id',incoming||'{"ply":0}'::jsonb);
 end if;
 if wins ? (current_item->>'id') then current_item:='null'::jsonb; end if;
 select coalesce(jsonb_object_agg(k,v),'{}'::jsonb) into missed
 from jsonb_each(missed) e(k,v) where not (wins ? k);
 s:=jsonb_build_object('devices',devices,'solved',wins,'dates',dates,'pending',missed,'active',current_item,'stamp',stamp);
 update diowed.training set state=s,updated_at=now() where telegram_id=tid;
 return s;
end;
$$;
revoke all on function public.diowed_sync(bigint,jsonb) from public,anon,authenticated;
grant execute on function public.diowed_sync(bigint,jsonb) to service_role;

create or replace function public.diowed_people(tid bigint, needle text, start_at int)
returns jsonb language plpgsql security definer set search_path='' as $$
begin
 if not exists(select 1 from diowed.roles where telegram_id=tid and role='developer') then
   return null;
 end if;
 return (
 with filtered as (
  select p.telegram_id,p.first_name,p.username,p.created_at,coalesce(r.role,'user') as role
  from diowed.profiles p left join diowed.roles r using(telegram_id)
  where strpos(lower(p.first_name||' @'||coalesce(p.username,'')),lower(left(needle,64)))>0
 ), page as (
  select * from filtered order by created_at desc, telegram_id desc limit 25 offset greatest(0,start_at)
 )
 select jsonb_build_object('total',(select count(*) from filtered),'people',
 coalesce((select jsonb_agg(to_jsonb(page)-'telegram_id' order by created_at desc,telegram_id desc) from page),'[]'::jsonb))
 );
end;
$$;
revoke all on function public.diowed_people(bigint,text,int) from public,anon,authenticated;
grant execute on function public.diowed_people(bigint,text,int) to service_role;
commit;
