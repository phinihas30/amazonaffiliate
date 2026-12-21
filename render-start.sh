#!/usr/bin/env bash
set -euo pipefail
: "${DATABASE_URL:?Set the private Neon connection string in Render}"
: "${SECRET_KEY:?Set a unique Django secret in Render}"
python manage.py check
python manage.py migrate --noinput
python manage.py create_superuser_from_env --skip-if-exists
exec gunicorn amazon.wsgi:application --bind "0.0.0.0:${PORT:-10000}" \
  --workers 1 --threads 4 --timeout 60 --no-control-socket
