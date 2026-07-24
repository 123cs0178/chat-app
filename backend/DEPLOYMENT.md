# Backend Deployment

## Render settings

Use these settings for the backend web service:

- Root Directory: `backend`
- Build Command: `pip install -r requirements.txt`
- Start Command: `bash start.sh`

## Required environment variables

Set these in Render under `chat-app-backend` -> `Environment`:

- `DATABASE_URL`
- `SECRET_KEY`
- `ALGORITHM`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `ALLOWED_ORIGINS`

For Supabase on Render, prefer the Session pooler connection string:

```text
postgresql://postgres.<PROJECT_REF>:<DATABASE_PASSWORD>@<POOLER_HOST>.pooler.supabase.com:5432/postgres?sslmode=require
```

Copy the exact string from Supabase Dashboard -> your project -> Connect -> Session pooler. The pooler host can vary by region, for example `aws-1-ap-south-1`. Replace the password only if Supabase asks you to, and make sure special characters in the password stay URL-encoded.

Do not use a local connection string such as `localhost` in Render. Render must use a hosted database URL, such as the Supabase pooler URL above.

## Fix for `tenant/user ... not found`

This error means Render reached the Supabase pooler, but the database username/project reference in `DATABASE_URL` does not match an active Supabase project. Re-copy the pooler URL from the same Supabase project you want this app to use, then save and redeploy the Render service.

After redeploying, the deploy should stop if migrations cannot connect to the database.
