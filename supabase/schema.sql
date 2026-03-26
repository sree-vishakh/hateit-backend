create extension if not exists "pgcrypto";

create table if not exists public.posts (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  content text not null check (char_length(content) between 1 and 300),
  created_at timestamptz not null default now()
);

alter table public.posts enable row level security;

create policy "Public can read posts"
on public.posts
for select
using (true);

create policy "Users can insert own posts"
on public.posts
for insert
to authenticated
with check (auth.uid() = user_id);
