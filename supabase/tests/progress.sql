begin;
do $$
declare a jsonb; b jsonb; x jsonb; y jsonb;
begin
perform public.diowed_login(999999999999991,null,'fixture');
a:='{"device":"A","rev":1,"moves":3,"correct":2,"dates":{"20000":true},"active":{"id":"q1"},"stamp":3,"solved":{"s1":true},"pending":{"s2":{"id":"s2"}}}';
b:='{"device":"B","rev":1,"moves":4,"correct":3,"dates":{"20001":true},"active":null,"stamp":4,"solved":{"s1":true,"s2":true},"pending":{}}';
perform public.diowed_sync(999999999999991,a);
x:=public.diowed_sync(999999999999991,b);
y:=public.diowed_sync(999999999999991,a);
if x<>y or not (x->'pending' ? 'q1') or x->'pending' ? 's2' or x->'devices'->'A'->>'moves'<>'3' or x->'devices'->'B'->>'moves'<>'4' or not (x->'dates' ?& array['20000','20001']) or public.diowed_people(999999999999991,'',0) is not null then raise exception 'merge failed';end if;
if (select count(*) from diowed.roles where role='developer')<>1 or not exists(select 1 from diowed.roles where role='developer' and (public.diowed_people(telegram_id,'',0)->>'total')::int>=1) then raise exception 'check developer';end if;
end; $$;
rollback;
select 'sync tests passed' as status, count(*) as registered from diowed.profiles;
