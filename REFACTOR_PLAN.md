# REFACTOR_PLAN.md — Recipe Box API

## Current Architecture

```text
app/
  __init__.py          # App factory (create_app), blueprint & extension registration
  extensions.py        # Shared extensions (db, migrate, cache, etc.)
  models.py            # SQLAlchemy models (User, Recipe, Tag, recipe_tags) + DB helpers
  routes_auth.py       # Auth blueprint: /register, /login
  routes_recipes.py    # Recipes blueprint: CRUD + /recipes/<id>/tags
  services/
    auth_service.py    # Password hashing, JWT creation/verification, @token_required
    recipe_service.py  # Business logic & (data, error) tuple responses for recipes & tags
migrations/            # Alembic migrations (including tags & recipe_tags)
wsgi.py                # Entry point for Flask CLI / WSGI server
