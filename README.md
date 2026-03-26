# Burnit Backend API

Backend for [burnit-blue.vercel.app](https://burnit-blue.vercel.app), built with Express + Supabase and deployable on Railway.

## Stack

- Node.js + TypeScript + Express
- Supabase (Auth + Postgres)
- Railway (API hosting)

## Local setup

1. Install dependencies:
   ```bash
   npm install
   ```
2. Copy env file and fill values:
   ```bash
   cp .env.example .env
   ```
3. Create DB schema in Supabase SQL editor:
   - run `supabase/schema.sql`
4. Start dev server:
   ```bash
   npm run dev
   ```

## Required environment variables

- `PORT` - API port (Railway injects this automatically)
- `SUPABASE_URL` - from Supabase project settings
- `SUPABASE_ANON_KEY` - from Supabase project API keys
- `SUPABASE_SERVICE_ROLE_KEY` - from Supabase project API keys (keep secret)
- `CORS_ORIGIN` - your frontend URL, e.g. `https://burnit-blue.vercel.app`

## API routes

- `GET /api/health` - health check
- `POST /api/auth/signup` - sign up user
- `POST /api/auth/signin` - sign in and return session/token
- `GET /api/posts` - list posts
- `POST /api/posts` - create post (requires `Authorization: Bearer <access_token>`)

## Deploy to Railway

1. Push this project to GitHub.
2. Create a new Railway project from the repo.
3. Set environment variables in Railway.
4. Railway will run:
   - build: `npm run build`
   - start: `npm run start`

## Frontend integration notes

- Set frontend API base URL to your Railway domain.
- Pass Supabase access token in `Authorization` header for protected endpoints.
