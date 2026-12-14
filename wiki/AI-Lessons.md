# AI Lessons Learned — website_template

This page captures what I learned while building, modernizing, and testing **website_template** with AI coding tools.

## Key Takeaways

- Upgrading from legacy South migrations to native Django migrations on Python 3.15 / Django 6.1 was dramatically faster with AI handling the mechanical rewrite while I verified schema parity.
- Tightening security settings, template rendering, and publishing workflows in a dedicated follow-up pass kept each PR focused and reviewable.
- Moving database and secret configuration into `.env.example` and CI workflow env vars eliminated hardcoded local settings.

## Workflow Notes

- I keep verification automated (unit tests, linters, or offline checks) so AI-assisted changes are validated objectively rather than by eye.
- I review security-sensitive paths—credentials, proxy headers, serialization, and file I/O—explicitly before publishing a repository.
