# Amazon Affiliate API on Render and Neon

This branch deploys the Django API and admin site. The React storefront stays separate. A fresh PostgreSQL database starts empty. Running migrations creates tables and does not import products, accounts or click history from Railway.

## Configure the backend

Use one free Render Python web service linked to this repository on branch `deploy/render-neon`. Leave the root directory blank. Reuse an existing service only after matching its repository and purpose. The [Blueprint](render.yaml) can also create the service for a new installation. Do not create a duplicate service.

| Setting | Value |
| --- | --- |
| Build command | `bash render-build.sh` |
| Start command | `bash render-start.sh` |
| Health check path | `/healthz/` |
| Automatic deploys | Off until verified |
| Python | 3.12 from [.python-version](.python-version). Clear any conflicting PYTHON_VERSION override. |

Set the following values privately in Render's environment settings. Never commit them or paste them into support tickets.

- `DATABASE_URL` — Copy the primary, direct PostgreSQL connection string from the selected Neon project's Connect dialog, with SSL enabled. A small single-worker API can use the direct endpoint for both migrations and requests. Use a dedicated database. Back up existing data before applying migrations to a populated database.
- `SECRET_KEY` — Generate a unique random secret. The Blueprint generates it automatically. For manual setup, use a password manager to generate at least 64 random characters.
- `CORS_ALLOWED_ORIGINS` — Exact storefront HTTPS origins separated by commas, without paths or trailing slashes.
- `DEBUG` — Set to `False`. Render production settings also disable debug automatically.
- `ALLOWED_HOSTS` — Optional additional host names without a scheme. Render's external host name is included automatically.
- `CSRF_TRUSTED_ORIGINS` — Optional trusted HTTPS origins for cross-origin form posts. The same-origin Django admin does not need this.
- Optional one-time admin bootstrap uses `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL` and `DJANGO_SUPERUSER_PASSWORD`. Provide all three or leave all three absent. Remove all three after a successful first sign-in and redeploy. Existing admins are preserved. There is no default login.

## Verify the service

1. Verify that the latest deploy shows the intended commit. The single-instance start script runs migrations before Gunicorn starts.
2. Open `/healthz/` for a lightweight process check, then `/api/products/` to check database access. An empty JSON list is normal on a fresh database. The root path has no storefront.
3. Confirm that `/admin/login/` loads with styles. Use Django admin for product updates. The public products API is read-only.
4. After verification, set the frontend's API origin to the Render URL and rebuild the frontend. Confirm that the browser can load the catalogue. Keep the old backend and its volume until the migration has been checked.

## Run tests locally

Use a disposable database or Django's local SQLite test database. Do not run tests with production credentials. With dependencies installed and a random SECRET_KEY, set DEBUG=True, leave RENDER and DATABASE_URL unset, and run `python manage.py test`. The health check avoids querying PostgreSQL so it does not keep a sleeping database awake.

The Render Free service can sleep after inactivity. The first request may take longer. A production service requiring persistent availability should use a suitable paid host.
