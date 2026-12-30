-- The Residency: accounts, saves, play metrics, online B2B, Billy limits.
-- Paste into the Supabase SQL editor of a NEW project. Runs once, all or nothing.
begin;

-- ============ tables ============
create table public.profiles(
  id uuid primary key references auth.users(id) on delete cascade,
  alias text not null default 'DJ' check (char_length(alias) between 1 and 28),
  rating int check (rating between 0 and 100),
  djscore int check (djscore between 0 and 100),
  momentum int not null default 0 check (momentum between -100 and 100),
  level int not null default 1 check (level between 1 and 100),
  sound text not null default '' check (char_length(sound)<=40),
  sets int not null default 0 check (sets between 0 and 1000000),
  look int not null default 1 check (look between 1 and 99),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now());

create table public.careers(
  user_id uuid primary key references auth.users(id) on delete cascade,
  data jsonb not null check (pg_column_size(data) < 1000000),
  version bigint not null default 1,
  updated_at timestamptz not null default now());

create table public.play_sessions(
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  platform text not null default 'web' check (char_length(platform)<=20),
  started_at timestamptz not null default now(),
  last_seen timestamptz not null default now(),
  play_seen timestamptz,                   -- last moment a set was running, on any of the player's devices
  online_seconds int not null default 0,   -- game open
  play_seconds int not null default 0);    -- inside a set
create index on public.play_sessions(user_id, last_seen desc);

create table public.daily_activity(
  user_id uuid not null references auth.users(id) on delete cascade,
  day date not null, sessions int not null default 0,
  online_seconds int not null default 0, play_seconds int not null default 0,
  primary key(user_id, day));
create index on public.daily_activity(day);

create table public.game_events(
  id bigint generated always as identity primary key,
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  name text not null check (name in ('set_started','set_finished','lesson_done','level_up','venue_unlocked','chapter_reached','badge_earned','b2b_started','b2b_finished','feedback')),
  props jsonb not null default '{}' check (pg_column_size(props) < 4000),
  at timestamptz not null default now());
create index on public.game_events(name, at);
create index on public.game_events(user_id, at);

create table public.b2b_lobby(
  user_id uuid primary key references auth.users(id) on delete cascade,
  seen_at timestamptz not null default now());

create table public.b2b_blocks(
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  blocked_id uuid not null references auth.users(id) on delete cascade,
  reason text not null default '' check (char_length(reason)<=500),
  at timestamptz not null default now(),
  primary key(user_id, blocked_id), check (user_id<>blocked_id));

create table public.b2b_matches(
  id uuid primary key default gen_random_uuid(),
  a uuid not null references auth.users(id) on delete cascade,
  b uuid not null references auth.users(id) on delete cascade,
  venue text not null default '' check (char_length(venue)<=40),
  turn uuid not null, turn_no int not null default 1,
  status text not null default 'active' check (status in ('active','finished','ended')),
  score_a int check (score_a between 0 and 100), score_b int check (score_b between 0 and 100),
  started_at timestamptz not null default now(), touched_at timestamptz not null default now(), ended_at timestamptz,
  check (a<>b));
create index on public.b2b_matches(a, started_at desc);
create index on public.b2b_matches(b, started_at desc);

create table public.b2b_invites(
  id uuid primary key default gen_random_uuid(),
  from_id uuid not null references auth.users(id) on delete cascade,
  to_id uuid not null references auth.users(id) on delete cascade,
  venue text not null default '' check (char_length(venue)<=40),
  status text not null default 'pending' check (status in ('pending','accepted','declined','cancelled')),
  match_id uuid references public.b2b_matches(id) on delete set null,
  created_at timestamptz not null default now(),
  expires_at timestamptz not null default now()+interval '60 seconds',
  check (from_id<>to_id));
create index on public.b2b_invites(to_id, created_at desc);
create index on public.b2b_invites(from_id, created_at desc);

-- ============ row level security ============
alter table public.profiles enable row level security;
alter table public.careers enable row level security;
alter table public.play_sessions enable row level security;
alter table public.daily_activity enable row level security;
alter table public.game_events enable row level security;
alter table public.b2b_lobby enable row level security;
alter table public.b2b_blocks enable row level security;
alter table public.b2b_matches enable row level security;
alter table public.b2b_invites enable row level security;

-- Supabase can grant everything to players by default: take it back, then give only what is needed.
revoke all on public.profiles, public.careers, public.play_sessions, public.daily_activity, public.game_events,
  public.b2b_lobby, public.b2b_blocks, public.b2b_matches, public.b2b_invites from public, anon, authenticated;
grant select on public.profiles, public.careers, public.play_sessions, public.daily_activity, public.game_events,
  public.b2b_lobby, public.b2b_blocks, public.b2b_matches, public.b2b_invites to authenticated;
grant update(alias,rating,djscore,momentum,level,sound,sets,look) on public.profiles to authenticated;
grant insert(name,props) on public.game_events to authenticated;
grant insert(blocked_id,reason), delete on public.b2b_blocks to authenticated;

create policy own_read on public.profiles for select to authenticated using (id=(select auth.uid()));
create policy own_update on public.profiles for update to authenticated using (id=(select auth.uid())) with check (id=(select auth.uid()));
create policy own_read on public.careers for select to authenticated using (user_id=(select auth.uid()));
create policy own_read on public.play_sessions for select to authenticated using (user_id=(select auth.uid()));
create policy own_read on public.daily_activity for select to authenticated using (user_id=(select auth.uid()));
create policy own_read on public.game_events for select to authenticated using (user_id=(select auth.uid()));
create policy own_insert on public.game_events for insert to authenticated with check (user_id=(select auth.uid()));
create policy own_read on public.b2b_lobby for select to authenticated using (user_id=(select auth.uid()));
create policy own_all on public.b2b_blocks for all to authenticated using (user_id=(select auth.uid())) with check (user_id=(select auth.uid()));
create policy mine on public.b2b_matches for select to authenticated using ((select auth.uid()) in (a,b));
create policy mine on public.b2b_invites for select to authenticated using ((select auth.uid()) in (from_id,to_id));

-- ============ what other players may see (runs as owner on purpose: only these columns leave) ============
create view public.public_players with (security_barrier=true) as
  select p.id, p.alias, p.rating, p.djscore, p.momentum, p.level, p.sound,p.look, p.sets,
    coalesce(l.seen_at > now()-interval '45 seconds', false) as available
  from public.profiles p left join public.b2b_lobby l on l.user_id=p.id
  where auth.uid() is not null and not exists (select 1 from public.b2b_blocks x
    where (x.user_id=auth.uid() and x.blocked_id=p.id) or (x.user_id=p.id and x.blocked_id=auth.uid()));
revoke all on public.public_players from public, anon, authenticated;
grant select on public.public_players to authenticated;

-- ============ functions ============
create function public.handle_new_player() returns trigger language plpgsql security definer set search_path='' as $$
begin
  insert into public.profiles(id, alias) values (new.id, coalesce(nullif(left(btrim(new.raw_user_meta_data->>'alias'),28),''),'DJ'));
  return new;
end $$;
create trigger on_player_created after insert on auth.users for each row execute function public.handle_new_player();

-- Invite only. The owner makes an invite with a password; an account can only be created with both, once.
create extension if not exists pgcrypto with schema extensions;
create schema if not exists private; revoke all on schema private from public, anon, authenticated;
create table private.invites(code uuid primary key default gen_random_uuid(), name text not null default '', pass text not null, made_at timestamptz not null default now(), expires_at timestamptz, used_by uuid, used_at timestamptz);
create function public.check_invite() returns trigger language plpgsql security definer set search_path='' as $$
declare i private.invites; c text:=new.raw_user_meta_data->>'invite'; k text:=new.raw_user_meta_data->>'invite_key';
begin
  if c is null or k is null or c !~* '^[0-9a-f-]{36}$' then raise exception 'invite needed'; end if;
  select * into i from private.invites where code=c::uuid for update;
  if not found or i.used_at is not null or i.expires_at<now() or i.pass<>extensions.crypt(k,i.pass) then raise exception 'invite not valid'; end if;
  update private.invites set used_by=new.id, used_at=now() where code=i.code;
  new.raw_user_meta_data:=new.raw_user_meta_data-'invite'-'invite_key';   -- the password is never kept
  return new;
end $$;
revoke all on function public.check_invite() from public, anon, authenticated;
create trigger invite_only before insert on auth.users for each row execute function public.check_invite();

create function public.touch_profile() returns trigger language plpgsql set search_path='' as $$
begin new.updated_at:=now(); return new; end $$;
create trigger touch before update on public.profiles for each row execute function public.touch_profile();

create function public.limit_events() returns trigger language plpgsql security definer set search_path='' as $$
begin
  if (select count(*) from public.game_events where user_id=new.user_id and at>now()-interval '1 hour') >= 500 then raise exception 'too many events'; end if;
  return new;
end $$;
create trigger limit_events before insert on public.game_events for each row execute function public.limit_events();

-- Saves only if nobody else saved since you loaded. On conflict the newer cloud copy comes back.
create function public.save_career(p_data jsonb, p_expected bigint) returns jsonb language plpgsql security definer set search_path='' as $$
declare me uuid:=auth.uid(); v bigint; r public.careers;
begin
  if me is null then raise exception 'not signed in'; end if;
  if jsonb_typeof(p_data) is distinct from 'object' then raise exception 'bad save'; end if;
  if p_expected=0 then
    insert into public.careers(user_id,data) values(me,p_data) on conflict do nothing returning version into v;
  else
    update public.careers set data=p_data, version=version+1, updated_at=now() where user_id=me and version=p_expected returning version into v;
  end if;
  if v is not null then return jsonb_build_object('ok',true,'version',v); end if;
  select * into r from public.careers where user_id=me;
  return jsonb_build_object('ok',false,'version',coalesce(r.version,0),'data',r.data);
end $$;

create function public.start_session(p_platform text default 'web') returns uuid language plpgsql security definer set search_path='' as $$
declare me uuid:=auth.uid(); sid uuid;
begin
  if me is null then raise exception 'not signed in'; end if;
  -- a refresh within two minutes carries on the same session
  select id into sid from public.play_sessions where user_id=me and last_seen>now()-interval '2 minutes' order by last_seen desc limit 1;
  if sid is not null then return sid; end if;
  insert into public.play_sessions(user_id,platform) values(me,left(coalesce(p_platform,'web'),20)) returning id into sid;
  insert into public.daily_activity(user_id,day,sessions) values(me,(now() at time zone 'utc')::date,1)
    on conflict(user_id,day) do update set sessions=public.daily_activity.sessions+1;
  return sid;
end $$;

-- The server clock does the counting, so nobody can claim hours they did not spend. Gaps over 90s count for nothing.
-- p_count=false moves the clock on without counting (coming back to a tab that was in the background).
create function public.heartbeat(p_session uuid, p_playing boolean default false, p_count boolean default true) returns boolean language plpgsql security definer set search_path='' as $$
declare me uuid:=auth.uid(); s public.play_sessions; d int; pl int;
begin
  select * into s from public.play_sessions where id=p_session and user_id=me for update;
  if not found or s.last_seen<now()-interval '30 minutes' then return false; end if;   -- away that long: the client starts a new session
  d:=floor(extract(epoch from now()-s.last_seen));
  if d>90 or not p_count then d:=0; end if;   -- under a second is simply 0
  -- set time has its own clock, so a phone sitting open on the menu does not eat the laptop's playing time
  pl:=case when p_playing and s.play_seen>=now()-interval '90 seconds' then floor(extract(epoch from now()-s.play_seen)) else 0 end;
  update public.play_sessions set online_seconds=online_seconds+d, play_seconds=play_seconds+pl,
    last_seen=case when d>0 then last_seen+d*interval '1 second' when last_seen>now()-interval '1 second' then last_seen else now() end,
    play_seen=case when pl>0 then play_seen+pl*interval '1 second' when p_playing then coalesce(case when play_seen>=now()-interval '90 seconds' then play_seen end, now()) else play_seen end where id=s.id;
  insert into public.daily_activity(user_id,day,online_seconds,play_seconds) values(me,(now() at time zone 'utc')::date,d,pl)
    on conflict(user_id,day) do update set online_seconds=public.daily_activity.online_seconds+d, play_seconds=public.daily_activity.play_seconds+pl;
  return true;
end $$;

create function public.my_stats() returns jsonb language sql stable security definer set search_path='' as $$
  select jsonb_build_object('sessions',coalesce(sum(sessions),0),'online_seconds',coalesce(sum(online_seconds),0),'play_seconds',coalesce(sum(play_seconds),0),'days_active',count(*))
  from public.daily_activity where user_id=auth.uid() $$;

create function public.set_available(p_on boolean) returns void language plpgsql security definer set search_path='' as $$
begin
  if auth.uid() is null then raise exception 'not signed in'; end if;
  if p_on then insert into public.b2b_lobby(user_id) values(auth.uid()) on conflict(user_id) do update set seen_at=now();
  else delete from public.b2b_lobby where user_id=auth.uid(); end if;
end $$;

create function public.send_invite(p_to uuid, p_venue text default '') returns uuid language plpgsql security definer set search_path='' as $$
declare me uuid:=auth.uid(); i uuid;
begin
  if me is null then raise exception 'not signed in'; end if;
  if me=p_to then raise exception 'cannot invite yourself'; end if;
  if not exists(select 1 from public.public_players where id=p_to and available) then raise exception 'player not available'; end if;
  if (select count(*) from public.b2b_invites where from_id=me and created_at>now()-interval '10 minutes')>=20 then raise exception 'too many invites'; end if;
  update public.b2b_invites set status='cancelled' where from_id=me and status='pending';
  insert into public.b2b_invites(from_id,to_id,venue) values(me,p_to,left(coalesce(p_venue,''),40)) returning id into i;
  return i;
end $$;

create function public.cancel_invite(p_invite uuid) returns void language sql security definer set search_path='' as $$
  update public.b2b_invites set status='cancelled' where id=p_invite and from_id=auth.uid() and status='pending' $$;

create function public.respond_invite(p_invite uuid, p_accept boolean) returns uuid language plpgsql security definer set search_path='' as $$
declare me uuid:=auth.uid(); i public.b2b_invites; m uuid;
begin
  select * into i from public.b2b_invites where id=p_invite and to_id=me for update;
  if not found then raise exception 'no such invite'; end if;
  if i.status<>'pending' then raise exception 'invite is no longer open'; end if;
  if not p_accept then update public.b2b_invites set status='declined' where id=i.id; return null; end if;
  if i.expires_at<now() then raise exception 'invite expired'; end if;
  if exists(select 1 from public.b2b_blocks where (user_id=me and blocked_id=i.from_id) or (user_id=i.from_id and blocked_id=me)) then raise exception 'player not available'; end if;
  -- lock both players in a fixed order so two accepts cannot double-book anyone
  perform 1 from public.profiles where id in (me,i.from_id) order by id for update;
  if exists(select 1 from public.b2b_matches where status='active' and touched_at>now()-interval '2 minutes' and (a in(me,i.from_id) or b in(me,i.from_id))) then raise exception 'already in a b2b'; end if;
  update public.b2b_matches set status='ended', ended_at=now() where status='active' and (a in(me,i.from_id) or b in(me,i.from_id));
  insert into public.b2b_matches(a,b,venue,turn) values(i.from_id,me,i.venue,i.from_id) returning id into m;
  update public.b2b_invites set status='accepted', match_id=m where id=i.id;
  delete from public.b2b_lobby where user_id in (me,i.from_id);
  return m;
end $$;

create function public.pass_turn(p_match uuid) returns jsonb language plpgsql security definer set search_path='' as $$
declare r public.b2b_matches;
begin
  update public.b2b_matches set turn=case when turn=a then b else a end, turn_no=turn_no+1, touched_at=now()
    where id=p_match and status='active' and turn=auth.uid() returning * into r;
  if not found then raise exception 'not your turn'; end if;
  return jsonb_build_object('turn',r.turn,'turn_no',r.turn_no);
end $$;

create function public.match_ping(p_match uuid) returns void language sql security definer set search_path='' as $$
  update public.b2b_matches set touched_at=now() where id=p_match and status='active' and auth.uid() in (a,b) $$;

-- Each player reports once. The match finishes when both scores are in.
create function public.submit_b2b_score(p_match uuid, p_score int) returns jsonb language plpgsql security definer set search_path='' as $$
declare me uuid:=auth.uid(); r public.b2b_matches;
begin
  update public.b2b_matches set
    score_a=case when a=me then coalesce(score_a,p_score) else score_a end,
    score_b=case when b=me then coalesce(score_b,p_score) else score_b end, touched_at=now()
    where id=p_match and status='active' and me in (a,b) returning * into r;
  if not found then raise exception 'no active match'; end if;
  if r.score_a is not null and r.score_b is not null then
    update public.b2b_matches set status='finished', ended_at=now() where id=r.id returning * into r;
  end if;
  return jsonb_build_object('status',r.status,'score_a',r.score_a,'score_b',r.score_b,
    'b2b',case when r.status='finished' then round((r.score_a+r.score_b)/2.0) end);
end $$;

create function public.end_match(p_match uuid) returns void language sql security definer set search_path='' as $$
  update public.b2b_matches set status='ended', ended_at=now() where id=p_match and status='active' and auth.uid() in (a,b) $$;

create function public.delete_my_account() returns void language plpgsql security definer set search_path='' as $$
begin if auth.uid() is null then raise exception 'not signed in'; end if; delete from auth.users where id=auth.uid(); end $$;

-- ============ owner-only area ============
create schema metrics;
revoke all on schema metrics from public, anon, authenticated;

-- Billy's spending limits. Change them any time: update metrics.billy_limits set per_player=50;
create table metrics.billy_limits(only_row boolean primary key default true check (only_row), per_player int not null default 30, everyone int not null default 1000);
insert into metrics.billy_limits default values;
create table metrics.billy_usage(user_id uuid not null references auth.users(id) on delete cascade, day date not null, questions int not null default 0, primary key(user_id,day));
create index on metrics.billy_usage(day);

-- Takes one question from today's allowance. False means no more today.
create function public.billy_take() returns boolean language plpgsql security definer set search_path='' as $$
declare me uuid:=auth.uid(); d date:=(now() at time zone 'utc')::date; l metrics.billy_limits; n int;
begin
  if me is null then return false; end if;
  select * into l from metrics.billy_limits;
  if (select coalesce(sum(questions),0) from metrics.billy_usage where day=d) >= l.everyone then return false; end if;
  insert into metrics.billy_usage(user_id,day,questions) select me,d,1 where l.per_player>0
    on conflict(user_id,day) do update set questions=metrics.billy_usage.questions+1 where metrics.billy_usage.questions<l.per_player returning questions into n;
  return n is not null;
end $$;

do $$ declare f text; begin
  foreach f in array array['handle_new_player()','touch_profile()','limit_events()'] loop
    execute format('revoke execute on function public.%s from public, anon, authenticated', f); end loop;
  foreach f in array array['save_career(jsonb,bigint)','start_session(text)','heartbeat(uuid,boolean,boolean)','my_stats()','set_available(boolean)','send_invite(uuid,text)',
    'cancel_invite(uuid)','respond_invite(uuid,boolean)','pass_turn(uuid)','match_ping(uuid)','submit_b2b_score(uuid,int)','end_match(uuid)','delete_my_account()','billy_take()'] loop
    execute format('revoke execute on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f); end loop;
end $$;

-- ============ realtime ============
alter publication supabase_realtime add table public.b2b_invites;
-- Private channel "match:<id>": only its two players may listen or send, and only while it is active.
create policy b2b_listen on realtime.messages for select to authenticated using (extension in ('broadcast','presence') and exists(
  select 1 from public.b2b_matches m where 'match:'||m.id::text=(select realtime.topic()) and m.status='active' and (select auth.uid()) in (m.a,m.b)));
create policy b2b_send on realtime.messages for insert to authenticated with check (extension in ('broadcast','presence') and exists(
  select 1 from public.b2b_matches m where 'match:'||m.id::text=(select realtime.topic()) and m.status='active' and (select auth.uid()) in (m.a,m.b)));

-- The walkable world: one channel per street or club, for signed-in players only. Positions and chat pass through and are never stored.
create policy world_listen on realtime.messages for select to authenticated using (extension in ('broadcast','presence') and (select realtime.topic()) ~ '^room:[a-z0-9_]{1,40}$');
create policy world_send on realtime.messages for insert to authenticated with check (extension in ('broadcast','presence') and (select realtime.topic()) ~ '^room:[a-z0-9_]{1,40}$');

-- ============ metrics: read in the Supabase dashboard (SQL editor), e.g. select * from metrics.daily_active; ============
create view metrics.daily_active as
  select day, count(*) as players, sum(sessions) as sessions, round(sum(online_seconds)/3600.0,1) as online_hours, round(sum(play_seconds)/3600.0,1) as play_hours
  from public.daily_activity group by day order by day desc;
create view metrics.session_length as
  select (started_at at time zone 'utc')::date as day, count(*) as sessions, round(avg(online_seconds)/60.0,1) as avg_minutes,
    round((percentile_cont(.5) within group (order by online_seconds)/60)::numeric,1) as median_minutes
  from public.play_sessions group by 1 order by 1 desc;
-- Only players whose day N is already over count toward day N; a day with nobody eligible is left out.
create view metrics.retention as
  with f as (select user_id, min(day) as d0 from public.daily_activity group by 1), n(n) as (values(1),(7),(30))
  select n.n as day_n, count(*) as eligible, count(a.user_id) as came_back, round(100.0*count(a.user_id)/count(*),1) as pct
  from n join f on f.d0+n.n < (now() at time zone 'utc')::date
  left join public.daily_activity a on a.user_id=f.user_id and a.day=f.d0+n.n group by n.n order by n.n;
create view metrics.player_time as
  select p.id, p.alias, p.level, p.rating, p.created_at as joined, coalesce(sum(d.sessions),0) as logins, count(d.day) as days_active,
    round(coalesce(sum(d.online_seconds),0)/3600.0,2) as online_hours, round(coalesce(sum(d.play_seconds),0)/3600.0,2) as play_hours, max(d.day) as last_day
  from public.profiles p left join public.daily_activity d on d.user_id=p.id group by p.id order by online_hours desc;
create view metrics.funnel as
  with t as (select count(*) as n from public.profiles), s(step,label,n) as (
    select 1,'signed up',(select n from t) union all
    select 2,'started a set',(select count(distinct user_id) from public.game_events where name='set_started') union all
    select 3,'finished a set',(select count(distinct user_id) from public.game_events where name='set_finished') union all
    select 4,'finished 5 sets',(select count(*) from (select 1 from public.game_events where name='set_finished' group by user_id having count(*)>=5) q) union all
    select 5,'finished a lesson',(select count(distinct user_id) from public.game_events where name='lesson_done') union all
    select 6,'reached level 3',(select count(*) from public.profiles where level>=3) union all
    select 7,'reached level 5',(select count(*) from public.profiles where level>=5) union all
    select 8,'finished an online b2b',(select count(distinct v.u) from public.b2b_matches m, lateral (values(m.a),(m.b)) v(u) where m.status='finished'))
  select step,label,n as players, round(100.0*n/nullif((select n from t),0),1) as pct_of_signups from s order by step;
create view metrics.billy_daily as select day, count(*) as players, sum(questions) as questions from metrics.billy_usage group by day order by day desc;
revoke all on all tables in schema metrics from public, anon, authenticated;
commit;

-- ============ the owner's numbers page inside the game ============
create table metrics.owners(email text primary key);   -- add your own address: insert into metrics.owners values('you@example.com');
revoke all on metrics.owners from public, anon, authenticated;
create function public.make_invite(p_name text, p_password text, p_days int default null) returns uuid language plpgsql security definer set search_path='' as $$
declare c uuid;
begin
  if auth.uid() is null or not exists(select 1 from auth.users u join metrics.owners o on lower(o.email)=lower(u.email) where u.id=auth.uid()) then raise exception 'owner only'; end if;
  if length(coalesce(p_password,''))<6 then raise exception 'password too short'; end if;
  insert into private.invites(name,pass,expires_at) values(left(coalesce(p_name,''),28),extensions.crypt(p_password,extensions.gen_salt('bf',10)),now()+make_interval(days=>p_days)) returning code into c;
  return c;
end $$;
revoke all on function public.make_invite(text,text,int) from public, anon; grant execute on function public.make_invite(text,text,int) to authenticated;
create function public.owner_dashboard() returns jsonb language plpgsql stable security definer set search_path='' as $$
begin
  if auth.uid() is null or not exists(select 1 from auth.users u join metrics.owners o on lower(o.email)=lower(u.email) where u.id=auth.uid()) then return null; end if;
  return jsonb_build_object(
    'players',(select count(*) from public.profiles),
    'online_hours',(select round(coalesce(sum(online_seconds),0)/3600.0,1) from public.daily_activity),
    'play_hours',(select round(coalesce(sum(play_seconds),0)/3600.0,1) from public.daily_activity),
    'active7',(select count(distinct user_id) from public.daily_activity where day>(now() at time zone 'utc')::date-7),
    'sets',(select count(*) from public.game_events where name='set_finished'),
    'daily',(select coalesce(jsonb_agg(x order by x.day),'[]') from (select * from metrics.daily_active limit 30) x),
    'sessions',(select coalesce(jsonb_agg(x order by x.day desc),'[]') from (select * from metrics.session_length limit 14) x),
    'retention',(select coalesce(jsonb_agg(x order by x.day_n),'[]') from metrics.retention x),
    'funnel',(select coalesce(jsonb_agg(x order by x.step),'[]') from metrics.funnel x),
    'people',(select coalesce(jsonb_agg(x order by x.online_hours desc),'[]') from (select alias,level,rating,joined,logins,days_active,online_hours,play_hours,last_day from metrics.player_time limit 100) x));
end $$;
revoke all on function public.owner_dashboard() from public, anon; grant execute on function public.owner_dashboard() to authenticated;
