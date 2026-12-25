-- Counts requests per visitor and for the whole site, so a public link can't drain the Sarvam credits.
-- Only the backend can call take_slot: it must send the secret whose SHA-256 is in private.limiter.
create schema if not exists private;
revoke all on schema private from public, anon, authenticated;

create table private.limiter (
  only_row boolean primary key default true check (only_row),
  secret_sha256 text not null,
  visitor_max int not null default 20,   -- per 10 minutes
  site_max int not null default 500      -- per day
);

create table private.usage (
  bucket text not null,
  window_start timestamptz not null,
  hits int not null default 1,
  primary key (bucket, window_start)
);

create function public.take_slot(visitor text, secret text) returns text
language plpgsql security definer set search_path = '' as $$
declare
  rules private.limiter;
  ten_minutes timestamptz := date_bin('10 minutes', now(), 'epoch');
  today timestamptz := date_trunc('day', now());
  used int;
begin
  select * into rules from private.limiter;
  if rules.secret_sha256 is distinct from encode(sha256(convert_to(coalesce(secret, ''), 'UTF8')), 'hex') then
    raise exception 'not allowed' using errcode = '42501';
  end if;

  delete from private.usage where window_start < now() - interval '2 days';

  insert into private.usage as u (bucket, window_start) values ('visitor:' || left(visitor, 64), ten_minutes)
    on conflict (bucket, window_start) do update set hits = u.hits + 1 returning hits into used;
  if used > rules.visitor_max then return 'visitor'; end if;

  insert into private.usage as u (bucket, window_start) values ('site', today)
    on conflict (bucket, window_start) do update set hits = u.hits + 1 returning hits into used;
  if used > rules.site_max then return 'site'; end if;
  return 'ok';
end $$;

revoke all on function public.take_slot(text, text) from public, authenticated;
grant execute on function public.take_slot(text, text) to anon;
