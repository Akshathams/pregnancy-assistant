#!/bin/sh
set -e

echo "Initializing database..."
uv run python -c "import db; db.init_db()"

echo "Starting application..."
exec uv run gunicorn --bind 0.0.0.0:5001 app:app