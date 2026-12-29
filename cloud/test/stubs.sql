create role anon nologin; create role authenticated nologin;
create schema auth; create table auth.users(id uuid primary key default gen_random_uuid(), raw_user_meta_data jsonb, email text);
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('request.uid',true),'')::uuid $$;
create schema realtime; create table realtime.messages(id bigint generated always as identity, topic text, extension text); alter table realtime.messages enable row level security;
create function realtime.topic() returns text language sql stable as $$ select nullif(current_setting('realtime.topic',true),'') $$;
create publication supabase_realtime;
grant usage on schema auth,realtime,public to anon,authenticated; grant select,insert on realtime.messages to authenticated;
alter default privileges in schema public grant all on tables to anon,authenticated;
alter default privileges in schema public grant execute on functions to anon,authenticated;
