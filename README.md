# Principal Systems website template

A small Django 5.2 LTS site for publishing white papers. Readers can browse at
`/whitepaper/`, and staff manage content at `/admin/`. Unpublished papers
aren't visible on either the public list or detail pages.

## Local setup

Use Python 3.10 or newer. From a clean clone:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. Sign in at
<http://127.0.0.1:8000/admin/> to start writing.

## Configuration

Set these variables in the environment or in a local `.env` file. Values
already set in the environment take precedence over the file.

| Variable | Purpose |
| --- | --- |
| `DEBUG` | Off by default. Set to `True` only for local development. |
| `SECRET_KEY` | A private, persistent Django signing key. Required when debug is off; local debug can use a key generated at process startup. |
| `ALLOWED_HOSTS` | Comma-separated hostnames without schemes or ports. Defaults to loopback hosts in debug and an empty list otherwise. |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated origins including the scheme, for legitimate cross-origin POSTs. Leave empty for same-origin use. |
| `SQLITE_PATH` | Path to the SQLite database; defaults to `db.sqlite3` in the repository directory. |
| `TRUST_X_FORWARDED_PROTO` | Off by default. Set to `True` only behind a trusted HTTPS-terminating proxy that strips client-supplied values and sets the header itself. |

## Authoring

In the admin, open **Posts** and choose **Add post**. Enter a title, select an
author, and write plain-text content (paragraph breaks are preserved). The
title suggests a URL slug; make it unique and keep it unchanged after
publication to avoid breaking links. **Published** is checked by default.
Uncheck it before saving if the post should remain a draft.

## Checks

With the virtual environment active and `.env` configured:

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
python manage.py collectstatic --noinput
```

## Production deployment

1. Keep `DEBUG=False`. Set `SECRET_KEY` in your hosting platform's secret
   store and set `ALLOWED_HOSTS` to the public hostname(s). Generate a new key
   with `python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'`
   and store it privately. **Rotate any key previously committed to Git**;
   replacing it here doesn't remove it from Git history.
2. Put SQLite on persistent, writable storage (`SQLITE_PATH`) and back it up.
   This default is intended for a small, single-instance deployment.
3. Run `python manage.py migrate` and `python manage.py collectstatic --noinput`
   before starting `gunicorn website.wsgi`. The `Procfile` uses Gunicorn, and
   WhiteNoise serves the collected static files.
4. Terminate TLS at your hosting platform or reverse proxy. If the proxy
   securely sets `X-Forwarded-Proto` and Gunicorn receives HTTP from it, enable
   `TRUST_X_FORWARDED_PROTO` to avoid redirect loops. Production settings
   redirect to HTTPS, secure session and CSRF cookies, and send a one-year
   HSTS header for the site hostname.

The native migrations target a fresh Django database. If you have data from
the original South/PostgreSQL installation, back it up and migrate it
separately: import authors and posts into a newly migrated database, resolve
blank or duplicate slugs before import, and verify links and publication
status before switching traffic. Do not run the new migrations against the
legacy database in place.
