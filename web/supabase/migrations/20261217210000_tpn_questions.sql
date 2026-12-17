-- Questions from the Puppet Network's websites, waiting for a host. Nobody can read or write these tables directly: the tpn-ask function does both.
create table if not exists public.tpn_questions (
  id bigint generated always as identity primary key,
  show text not null check (show in ('linda', 'desire', 'barry')),
  who text not null,                       -- a one-way fingerprint for the twenty-minute rule, never an address
  name text not null check (char_length(name) <= 40),
  body text not null check (char_length(body) between 3 and 220),
  created_at timestamptz not null default now(),
  taken_at timestamptz
);
create index if not exists tpn_questions_waiting on public.tpn_questions (show, created_at) where taken_at is null;
create index if not exists tpn_questions_who on public.tpn_questions (who, created_at);
alter table public.tpn_questions enable row level security;
revoke all on public.tpn_questions from anon, authenticated;

-- Which studio PC may collect for a show. The first PC to call before claim_until registers its own random key (kept here only as a hash); after that nobody else can.
create table if not exists public.tpn_desks (
  show text primary key check (show in ('linda', 'desire', 'barry')),
  key_hash text,
  claim_until timestamptz not null,
  claimed_at timestamptz,
  seen_at timestamptz
);
alter table public.tpn_desks enable row level security;
revoke all on public.tpn_desks from anon, authenticated;
insert into public.tpn_desks(show, claim_until) values ('desire', now()) on conflict (show) do nothing;
