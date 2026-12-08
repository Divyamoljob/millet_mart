# AGENTS.md

## Project snapshot

This repository is a Django-based e-commerce project for Millet Mart, a health-food storefront focused on millet powders and related products.

- Main project: `millet_mart/`
- Customer app: `shop/`
- Admin app: `admin_panel/`
- Shared templates: `templates/`
- Static assets: `static/`
- Default database: SQLite (`db.sqlite3`)

For the full project overview, setup steps, and demo flows, see [README.md](README.md).

## Architecture and conventions

- Follow the Django MVT pattern: models in app files, views in `views.py`, templates in each app's `templates/` folder.
- Keep customer-facing logic in `shop/` and admin-only logic in `admin_panel/`.
- Reuse the existing naming conventions for routes, template names, and authentication flows instead of introducing new patterns.
- This project uses app-specific template folders, such as `shop/templates/shop/` and `admin_panel/templates/admin_panel/`.
- Static and media files are configured in `millet_mart/settings.py` and should remain aligned with the current Django settings.

## Key commands

Run these from the project root:

- Install dependencies: `pip install -r requirements.txt`
- Create migrations for the shop app: `python manage.py makemigrations shop`
- Apply migrations: `python manage.py migrate`
- Seed demo products and users: `python manage.py seed_data`
- Start local dev server: `python manage.py runserver`
- Or use the Windows helper: `run_server.bat`
- Run tests: `python manage.py test shop`
- Create a superuser: `python manage.py createsuperuser`

## Project-specific guidance

- The repo already includes seeded demo accounts and product data. Prefer reusing these flows when validating changes.
- Customer and admin features are intentionally split. Do not move admin-only logic into the customer app or vice versa unless the work clearly requires it.
- Keep templates consistent with the existing styling system in `static/css/style.css` and `static/js/main.js`.
- If you add forms or views, name them in the same style as the current Django conventions and wire them into the existing URLs with matching template references.
- For stock/order flows, be careful to preserve transaction safety and inventory updates in the same pattern already used in the project.
- Prefer the smallest possible change that matches the existing structure.

## Helpful files to inspect first

- [millet_mart/settings.py](millet_mart/settings.py)
- [shop/models.py](shop/models.py)
- [shop/views.py](shop/views.py)
- [shop/urls.py](shop/urls.py)
- [admin_panel/views.py](admin_panel/views.py)
- [admin_panel/urls.py](admin_panel/urls.py)
- [templates/base.html](templates/base.html)
- [templates/admin_base.html](templates/admin_base.html)

## Working expectations

- Avoid unnecessary framework churn; this is a straightforward Django project.
- Keep code readable and beginner-friendly.
- Validate with the project’s normal test and run commands when changing behavior, especially around authentication, orders, cart workflows, inventory, or admin actions.
- If documentation is needed for a change, prefer updating [README.md](README.md) instead of duplicating setup guidance in multiple files.
