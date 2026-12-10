# website_template

Django site for Principal Systems: a homepage, a "white papers" app (`psl`) and the Django admin.

## Requirements

- Python 3.15.3 (see `.python-version`)
- Django 6.1.4 (see `requirements.txt`)
- PostgreSQL 15 or newer (Django 6.1 refuses to connect to older servers)

## Configuration

Settings live in the `website/settings/` package (`base.py`, overridden by `local.py`).
Configuration comes from environment variables (see `.env.example`):

| Variable | Purpose | Default |
| --- | --- | --- |
| `DATABASE_URL` | Database connection URL, parsed by dj-database-url | required |
| `DJANGO_SECRET_KEY` | Django `SECRET_KEY` | insecure dev-only value |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated `ALLOWED_HOSTS` | `*` |

## Local setup

```sh
python3.15 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgres://USER:PASSWORD@localhost:5432/DBNAME
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000 --noreload
```

Pages: `/`, `/whitepaper/`, `/admin/`.

## Tests

```sh
python manage.py test
```

## Upgrading an existing database created with South (Django 1.5)

South has been replaced by Django's built-in migrations. Point `DATABASE_URL` at a
PostgreSQL 15+ server holding the existing data and run once:

```sh
python manage.py migrate --fake-initial
```

This marks the initial migrations for tables that already exist as applied and then
applies Django's later schema changes to the auth/contenttypes/admin/sites tables.
The old `south_migrationhistory` table is no longer used and can be dropped.
