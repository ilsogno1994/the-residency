\set ON_ERROR_STOP 1
\set A '''00000000-0000-0000-0000-00000000000a'''
\set B '''00000000-0000-0000-0000-00000000000b'''
\set X '''00000000-0000-0000-0000-00000000000c'''
create function public.t(ok boolean, what text) returns void language plpgsql as $$ begin if ok is not true then raise exception 'FAIL %',what; end if; raise notice 'ok %',what; end $$;
create function public.denied(q text, what text) returns void language plpgsql as $$ begin begin execute q; exception when others then raise notice 'ok % (%)',what,sqlerrm; return; end; raise exception 'FAIL allowed: %',what; end $$;
select denied($$insert into auth.users(raw_user_meta_data) values('{"alias":"Nope"}')$$,'no account without an invite');
alter table auth.users disable trigger invite_only;
insert into auth.users values(:A,'{"alias":"Ana"}'),(:B,'{"alias":"Bo"}'),(:X,null);
select t((select alias from profiles where id=:A)='Ana' and (select alias from profiles where id=:X)='DJ','profile created on signup');
set role authenticated; set request.uid='00000000-0000-0000-0000-00000000000a';
select t((select count(*) from profiles)=1,'only own profile'); select t((select count(*) from public_players)=3,'public view shows all');
update profiles set alias='Hacked' where id=:B; select t((select alias from public_players where id=:B)='Bo','cannot edit others');
select denied('update profiles set created_at=now()','cannot edit joined date');
select denied('update profiles set rating=999','rating capped');
select t((save_career('{"xp":1}',0)->>'version')='1','first save'); select t((save_career('{"xp":2}',1)->>'version')='2','second save');
select t((save_career('{"xp":9}',1)->>'ok')='false' and (save_career('{"xp":9}',1)->'data'->>'xp')='2','stale save returns cloud copy');
select denied('insert into careers(user_id,data) values(auth.uid(),''{}'')','no direct career write');
insert into game_events(name,props) values('set_started','{}'),('set_finished','{}');
select denied('insert into game_events(name) values(''nonsense'')','unknown event');
select denied('insert into game_events(name,user_id) values(''set_started'','||quote_literal(:B)||')','event for other user');
select start_session() as sid \gset
select t(start_session()=:'sid','refresh keeps session');
reset role; update play_sessions set last_seen=now()-interval '60 seconds', play_seen=now()-interval '60 seconds'; set role authenticated;
select t(heartbeat(:'sid',true),'heartbeat'); select t((my_stats()->>'play_seconds')::int=60 and (my_stats()->>'online_seconds')::int=60,'60s counted');
reset role; update play_sessions set last_seen=now()-interval '60 seconds'; set role authenticated;
select heartbeat(:'sid',false,false); select t((my_stats()->>'online_seconds')::int=60,'background time not counted');
reset role; update play_sessions set last_seen=now()-interval '20 seconds', play_seen=now()-interval '20 seconds'; set role authenticated;
select heartbeat(:'sid',false); select heartbeat(:'sid',true); select t((my_stats()->>'play_seconds')::int=80 and (my_stats()->>'online_seconds')::int=80,'idle second device does not eat playing time'); 
reset role; update play_sessions set play_seconds=60; update daily_activity set play_seconds=60; update play_sessions set last_seen=now()-interval '10 minutes', play_seen=now()-interval '10 minutes'; set role authenticated;
select heartbeat(:'sid',true); select t((my_stats()->>'play_seconds')::int=60,'long gap not counted');
reset role; update play_sessions set last_seen=now()-interval '1 hour'; set role authenticated;
select t(not heartbeat(:'sid',true) and start_session()<>:'sid','an hour away is a new session');
select t((my_stats()->>'sessions')::int=2,'two logins counted');
select denied('update play_sessions set play_seconds=99999','cannot fake time'); select denied('select * from metrics.daily_active','metrics hidden'); select denied('select * from metrics.player_time','player metrics hidden');
select denied('update metrics.billy_limits set per_player=999','cannot raise Billy limit');
reset role; update metrics.billy_limits set per_player=2, everyone=3; set role authenticated;
select t(billy_take() and billy_take() and not billy_take(),'Billy per-player limit');
select denied(format('select send_invite(%L)',:B),'cannot invite unavailable');
set request.uid='00000000-0000-0000-0000-00000000000b';
select t(billy_take() and not billy_take(),'Billy total daily limit');
select t((select count(*) from careers)=0 and (select count(*) from game_events)=0 and (select count(*) from play_sessions)=0,'B sees none of A data');
select t(not heartbeat(:'sid',true),'B cannot beat A session'); select set_available(true);
set request.uid='00000000-0000-0000-0000-00000000000a'; select send_invite(:B,'spotlight') as inv \gset
select denied(format('select respond_invite(%L,true)',:'inv'),'sender cannot accept own');
set request.uid='00000000-0000-0000-0000-00000000000c'; select t((select count(*) from b2b_invites)=0,'stranger cannot see invite'); select denied(format('select respond_invite(%L,true)',:'inv'),'stranger cannot accept');
set request.uid='00000000-0000-0000-0000-00000000000b'; select respond_invite(:'inv',true) as m \gset
select denied(format('select respond_invite(%L,true)',:'inv'),'no double accept'); select denied(format('select pass_turn(%L)',:'m'),'B cannot pass A turn');
select set_config('realtime.topic','match:'||:'m',false);
insert into realtime.messages(topic,extension) values('x','broadcast');
set request.uid='00000000-0000-0000-0000-00000000000c'; select t((select count(*) from b2b_matches)=0,'stranger cannot see match');
select denied('insert into realtime.messages(topic,extension) values(''x'',''broadcast'')','stranger cannot use match channel'); select t((select count(*) from realtime.messages)=0,'stranger cannot listen');
select set_config('realtime.topic','room:pacha',false); insert into realtime.messages(topic,extension) values('r','broadcast'); select t((select count(*) from realtime.messages)>0,'signed-in players share a club channel'); select set_config('realtime.topic','room:Bad Name!',false); select denied('insert into realtime.messages(topic,extension) values(''r'',''broadcast'')','made-up channel names are refused');
set role anon; select set_config('realtime.topic','room:pacha',false); select denied('insert into realtime.messages(topic,extension) values(''r'',''broadcast'')','not signed in: no club channel'); set role authenticated; select set_config('realtime.topic','match:'||:'m',false);
set request.uid='00000000-0000-0000-0000-00000000000a'; select t((select count(*) from realtime.messages)>=1,'player can listen');
select t((pass_turn(:'m')->>'turn')::uuid=:B,'turn passes'); select submit_b2b_score(:'m',80); select t((submit_b2b_score(:'m',100)->>'score_a')='80','score only once');
set request.uid='00000000-0000-0000-0000-00000000000b'; select t((submit_b2b_score(:'m',90)->>'b2b')='85','combined score');
insert into b2b_blocks(blocked_id) values(:A); select set_available(true);
set request.uid='00000000-0000-0000-0000-00000000000a'; select t((select count(*) from public_players where id=:B)=0,'blocked player hidden'); select denied(format('select send_invite(%L)',:B),'blocked cannot invite');
set role anon; set request.uid=''; select denied('select * from public_players','anon: no players'); select denied('select * from profiles','anon: no profiles'); select denied('select set_available(true)','anon: no functions'); select denied('select billy_take()','anon: no Billy');
reset role; insert into daily_activity(user_id,day,sessions,online_seconds) values(:X,current_date-10,1,600),(:X,current_date-9,1,600),(:B,current_date-10,1,60);
select t((select pct from metrics.retention where day_n=1)=50.0 and (select came_back from metrics.retention where day_n=7)=0 and not exists(select 1 from metrics.retention where day_n=30),'retention math');
select t((select players from metrics.funnel where step=3)=1 and (select players from metrics.funnel where step=8)=2,'funnel math'); select t((select count(*) from metrics.daily_active)>=3 and (select count(*) from metrics.session_length)=1 and (select count(*) from metrics.player_time)=3 and (select questions from metrics.billy_daily)=3,'metric views run');
set role authenticated; select set_config('request.uid',:B,false); select t(owner_dashboard() is null,'numbers page closed to players'); reset role; update auth.users set email='stef@test' where id=:A; insert into metrics.owners values('Stef@test'); set role authenticated; select set_config('request.uid',:A,false); select t((owner_dashboard()->>'players')::int=3 and jsonb_array_length(owner_dashboard()->'funnel')=8 and jsonb_array_length(owner_dashboard()->'people')=3,'numbers page opens for the owner'); reset role;
alter table auth.users enable trigger invite_only; select set_config('request.uid',:B,false); set role authenticated; select denied($$select make_invite('x','secret1')$$,'players cannot make invites');
select set_config('request.uid',:A,false); select make_invite('New one','secret1') as inv2 \gset
select denied('select * from private.invites','invites are private'); reset role;
select denied(format('insert into auth.users(raw_user_meta_data) values(jsonb_build_object(''invite'',%L,''invite_key'',''wrong'')) ',:'inv2'),'wrong invite password');
insert into auth.users(id,raw_user_meta_data) values('00000000-0000-0000-0000-00000000000d',jsonb_build_object('alias','New','invite',:'inv2','invite_key','secret1')); select t((select raw_user_meta_data='{"alias":"New"}' from auth.users where id='00000000-0000-0000-0000-00000000000d'),'invited player gets in, password not kept');
select denied(format('insert into auth.users(raw_user_meta_data) values(jsonb_build_object(''invite'',%L,''invite_key'',''secret1'')) ',:'inv2'),'invite works once'); delete from auth.users where id='00000000-0000-0000-0000-00000000000d';
select set_config('request.uid',:A,false); set role authenticated; select delete_my_account(); reset role; select t(not exists(select 1 from careers) and (select count(*) from profiles)=2,'account deletion clears data');
