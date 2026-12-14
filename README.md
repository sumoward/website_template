# website_template

Django site for Principal Systems: a homepage, a "white papers" app (`psl`) and the Django admin.

## Requirements

- Python 3.15.3 (see `.python-version`)
- Django 6.1.4 (see `requirements.txt`)
- PostgreSQL 15 or newer (Django 6.1 refuses to connect to older servers)

## Configuration

Settings live in the `website/settings/` package. Set values in your
environment or in a local `.env` file (see `.env.example`). Environment
variables take precedence over the file.

| Variable | Purpose | Default |
| --- | --- | --- |
| `DATABASE_URL` | Database connection URL, parsed by dj-database-url | required |
| `DJANGO_DEBUG` | Set to `True` only for local development | `False` |
| `DJANGO_SECRET_KEY` | Private signing key | Required outside debug; generated at process startup in debug if omitted |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hostnames without schemes or ports | Loopback hosts in debug; empty in production |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Comma-separated trusted origins including their schemes | Empty; leave unset for same-origin requests |
| `DJANGO_TRUST_X_FORWARDED_PROTO` | Trust the proxy's HTTPS indicator | `False` |

## Local setup

```sh
python3.15 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
# Edit .env to set DATABASE_URL for a PostgreSQL database and role you own.
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. Browse at `/whitepaper/` and open
individual papers at `/whitepaper/<slug>/`.

## Authoring

Sign in at `/admin/`, then choose **Posts → Add post**. Enter a title, select
an author and write plain-text content. Pick a unique slug and keep it
unchanged after publication to preserve the URL. **Published** is checked by
default; uncheck it for drafts, which are not accessible through public URLs.

## Checks

Use a local PostgreSQL role allowed to create a temporary test database.

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
python manage.py collectstatic --noinput
```

## Production

- Keep `DJANGO_DEBUG=False`. Set `DATABASE_URL`, `DJANGO_ALLOWED_HOSTS`,
  and a persistent `DJANGO_SECRET_KEY` in your deployment environment.
  **Rotate any key previously committed to Git.** Generate a new one with
  `python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'`
  and store it privately.
- Back up the database, run `python manage.py migrate` and
  `python manage.py collectstatic --noinput`, then start `gunicorn website.wsgi`.
  WhiteNoise serves the collected assets.
- Configure TLS at the hosting platform or reverse proxy. Enable
  `DJANGO_TRUST_X_FORWARDED_PROTO` only if that proxy strips client-supplied
  forwarding headers and sets `X-Forwarded-Proto` itself. With debug off,
  Django redirects to HTTPS, uses secure cookies, and sends HSTS.

## Upgrading an existing database created with South (Django 1.5)

South has been replaced by Django's built-in migrations. Point `DATABASE_URL` at a
PostgreSQL 15+ server holding the existing data and run once:

```sh
python manage.py migrate --fake-initial
```

This marks the initial migrations for tables that already exist as applied and then
applies Django's later schema changes to the auth/contenttypes/admin/sites tables.
The old `south_migrationhistory` table is no longer used and can be dropped.

The slug migration preserves unique URLs. For duplicates, it keeps the
original URL on the newest published post (or newest draft if there are no
published posts), assigns unique URLs to the other posts, and fills blank slugs.

## Documentation

- [Wiki seed pages](wiki/Home.md) in this repository (to be published to the GitHub wiki)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Code of conduct](CODE_OF_CONDUCT.md)

## Licence

MIT — see [LICENSE](LICENSE).
