# Deployment Guide (Free Serverless)

This project is best deployed as two separate Vercel projects on the free tier:

1. Backend API (FastAPI)
2. Frontend Web App (Next.js)

## Why this split

- FastAPI and Next.js each get their own serverless runtime.
- You can scale and redeploy independently.
- This keeps setup simple and fully on free plans.

## Prerequisites

- GitHub repository connected to Vercel
- Vercel account (Hobby plan)
- Anthropic API key
- Supabase project

## 1) Deploy Backend API

Create a Vercel project with:

- Root directory: repository root
- Framework preset: Other

The repo includes a ready config at `vercel.json` that routes all API paths to `api/main.py`.

### Backend Environment Variables

Set in Vercel Project Settings -> Environment Variables:

- `ANTHROPIC_API_KEY` = your key
- `FRONTEND_ORIGINS` = comma-separated allowed frontend URLs
- `SUPABASE_URL` = `https://your-project-ref.supabase.co`
- `SUPABASE_JWT_AUDIENCE` = `authenticated`

Example:

`https://your-frontend.vercel.app,http://localhost:3000`

Backend `api/v1` routes validate Supabase bearer tokens using the project's JWKS endpoint.
The frontend API client now forwards the active Supabase access token automatically.

### Verify backend

After deploy, test:

- `https://your-backend.vercel.app/health`
- `https://your-backend.vercel.app/docs`

## 2) Deploy Frontend Web App

Create a second Vercel project with:

- Root directory: `frontend`
- Framework preset: Next.js (auto-detected)

### Frontend Environment Variables

Set:

- `NEXT_PUBLIC_API_URL` = `https://your-backend.vercel.app`
- `NEXT_PUBLIC_SUPABASE_URL` = `https://your-project-ref.supabase.co`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY` = your Supabase anon key

Then redeploy frontend after setting env vars.

## 3) Configure Supabase Email Auth

In Supabase dashboard:

- Go to Authentication -> Providers -> Email and enable Email provider
- Enable Email + Password sign-in
- Optionally enable Email confirmation

Set URL configuration (Authentication -> URL Configuration):

- Site URL: your frontend URL, e.g. `https://your-frontend.vercel.app`
- Redirect URLs: add `https://your-frontend.vercel.app/auth`

The frontend protects these routes via middleware and redirects unauthenticated users to `/auth`:

- `/screen`
- `/portfolio`
- `/chat`
- `/issi`

## 4) Update CORS if frontend URL changes

Backend CORS uses `FRONTEND_ORIGINS` from env.
If you add domains later, update this variable and redeploy backend.

## Local Development

Backend `.env` example keys are in `.env.example`.
Frontend env example is in `frontend/.env.example`.

## Notes about free tier

- Cold starts are normal on idle serverless functions.
- External API usage (Anthropic, market data) still incurs provider costs based on your own account limits.
- Keep payloads small and timeout-sensitive endpoints optimized.
