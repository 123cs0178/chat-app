#!/bin/bash
# Run database migrations then start the server
# Render calls this as the start command

alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port $PORT
