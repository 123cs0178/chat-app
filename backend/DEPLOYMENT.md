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

For Supabase on Render, use the Session pooler connection string:

```text
postgresql://postgres.yzsixdtdjaadeydhylcq:nFwswnLnczKsb5hB@aws-1-ap-south-1.pooler.supabase.com:5432/postgres?sslmode=require
```

Copy the exact string from Supabase Dashboard -> your project -> Connect -> Session pooler, then replace `[YOUR-PASSWORD]` with your database password. The pooler host can vary by project and region, for example `aws-0-ap-south-1` or `aws-1-ap-south-1`, so do not hand-build it from memory.

Do not use a local connection string such as `localhost` in Render. Render must use a hosted database URL, such as the Supabase pooler URL above.

## Fix for `tenant/user ... not found`

This error means Render reached the Supabase pooler, but the database username/project reference, pooler host, or project behind `DATABASE_URL` does not match an active Supabase project. Re-copy the Session pooler URL from the same Supabase project you want this app to use, then save and redeploy the Render service.

If the URL currently uses port `6543`, switch to the Session pooler URL on port `5432` for this persistent FastAPI service. Supabase's transaction pooler on port `6543` is intended for short-lived serverless or edge connections.

## Fix for `password authentication failed for user "postgres"`

This means the URL is pointing at a Supabase pooler host but is trying to log in as plain `postgres`. Pooler usernames must include the project ref:

```text
postgres.yzsixdtdjaadeydhylcq
```

The full URL must look like:

```text
postgresql://postgres.yzsixdtdjaadeydhylcq:<PASSWORD>@aws-1-ap-south-1.pooler.supabase.com:5432/postgres?sslmode=require
```

If the username already includes the project ref and this error still appears, the password is wrong. Reset the database password in Supabase Database Settings, update `DATABASE_URL` in Render, and redeploy.

On the next deploy, logs should show:

```text
Database config: user=postgres.yzsixdtdjaadeydhylcq host=aws-1-ap-south-1.pooler.supabase.com port=5432
```

After redeploying, the deploy should stop if migrations cannot connect to the database.
