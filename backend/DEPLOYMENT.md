# Backend Deployment

## Render settings

Use these settings for the backend web service:

- Root Directory: `backend`
- Build Command: `pip install -r requirements.txt`
- Start Command: `bash start.sh`

## Required environment variables

Set these in Render under `chat-app-backend` -> `Environment`:

**Recommended (use separate DB vars on Render):**

- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`
- `DB_NAME`
- `DB_SSLMODE`
- `SECRET_KEY`
- `ALGORITHM`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `ALLOWED_ORIGINS`

For your Supabase project, set:

```text
DB_USER=postgres.yzsixdtdjaadeydhylcq
DB_PASSWORD=<your raw Supabase password>
DB_HOST=aws-1-ap-south-1.pooler.supabase.com
DB_PORT=5432
DB_NAME=postgres
DB_SSLMODE=require
```

Use the **raw password** in `DB_PASSWORD`. Do not URL-encode it. The app encodes it safely when building the connection string.

Remove `DATABASE_URL` from Render if you switch to the separate vars above. If both are set, the app prefers `DB_USER` + `DB_PASSWORD` + `DB_HOST`.

Copy host and user from Supabase Dashboard -> your project -> Connect -> Session pooler. The pooler host can vary by project and region, for example `aws-0-ap-south-1` or `aws-1-ap-south-1`, so do not hand-build it from memory.

Do not use a local connection string such as `localhost` in Render. Render must use a hosted database URL, such as the Supabase pooler URL above.

## Why not use `DATABASE_URL` on Render?

If your Supabase password contains special characters such as `%`, `/`, or `&`, a single `DATABASE_URL` often breaks on Render because:

1. Render may decode `%` sequences in environment variables.
2. An unencoded `/` in the password breaks URL parsing.
3. The app then connects as the wrong user, and logs show `password authentication failed for user "postgres"`.

Use the separate `DB_*` variables instead, or reset the Supabase password to letters and numbers only.

## Fix for `tenant/user ... not found`

This error means Render reached the Supabase pooler, but the database username/project reference, pooler host, or project behind `DATABASE_URL` does not match an active Supabase project. Re-copy the Session pooler URL from the same Supabase project you want this app to use, then save and redeploy the Render service.

If the URL currently uses port `6543`, switch to the Session pooler URL on port `5432` for this persistent FastAPI service. Supabase's transaction pooler on port `6543` is intended for short-lived serverless or edge connections.

## Fix for `password authentication failed for user "postgres"`

This usually means Render mangled a single `DATABASE_URL` because the password contains special characters. Switch to separate env vars:

```text
DB_USER=postgres.yzsixdtdjaadeydhylcq
DB_PASSWORD=<raw password>
DB_HOST=aws-1-ap-south-1.pooler.supabase.com
DB_PORT=5432
DB_NAME=postgres
DB_SSLMODE=require
```

Delete `DATABASE_URL` from Render, save, and redeploy. On the next deploy, logs should show:

```text
Database config: user=postgres.yzsixdtdjaadeydhylcq host=aws-1-ap-south-1.pooler.supabase.com port=5432
```

If the username in that log line is not `postgres.yzsixdtdjaadeydhylcq`, the env vars were not saved correctly.

If you still use `DATABASE_URL`, pooler usernames must include the project ref:

```text
postgres.<PROJECT_REF>
```

If the username already includes the project ref and this error still appears, the password is wrong. Reset the database password in Supabase Database Settings, update Render, and redeploy.

## Fix for `tenant/user postgres.<PROJECT_REF> not found`

This means Render received the example text literally. Replace `<PROJECT_REF>` with your actual Supabase project ref. For your screenshot, replace:

```text
postgres.<PROJECT_REF>
```

with:

```text
postgres.yzsixdtdjaadeydhylcq
```

Also replace `[YOUR-PASSWORD]` or `<URL_ENCODED_DATABASE_PASSWORD>` with the real database password.

After redeploying, the deploy should stop if migrations cannot connect to the database.
