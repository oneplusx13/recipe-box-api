# Recipe Box API

A modular Python/Flask REST API for managing recipes, backed by SQLite and Flask-SQLAlchemy, featuring JWT authentication, role-based access control, and read caching with write invalidation.

## Features

- **User Authentication:** Registration (`POST /register`) and login (`POST /login`) with `pbkdf2:sha256` password hashing and HS256 JWT tokens (`python-jose`).
- **Role-Based Access Control:** Protected write routes verify Bearer tokens and enforce ownership (`user_id`) or `admin` role checks (`401` for missing/invalid tokens, `403` for unauthorized edits/deletes).
- **Modular Architecture:** Blueprint routing (`app/routes_recipes.py`), service layer (`app/services/`), SQLAlchemy ORM models (`app/models.py`), and shared extensions (`app/extensions.py`).
- **Response Caching & Invalidation:** `GET /recipes` is cached via `Flask-Caching` (`SimpleCache`) with a 30-second TTL under `key_prefix="recipes_list"`, and invalidated on `POST`, `PATCH`, and `DELETE` to prevent stale reads.

## Tech Stack

- **Framework:** Flask
- **ORM / Database:** Flask-SQLAlchemy + SQLite (`instance/recipes.db` for dev, `instance/test_recipes.db` for testing)
- **Auth:** `python-jose` (HS256 JWT), `werkzeug.security`
- **Caching:** `Flask-Caching` (`SimpleCache`)

## Setup & Running Locally

```bash
# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the development server
flask run
```

The API runs by default at `http://127.0.0.1:5000`.

## API Endpoints

### Auth

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/register` | Public | Register a new user (`username`, `email`, `password`). |
| `POST` | `/login` | Public | Authenticate and receive a JWT `access_token`. |

### Recipes

| Method | Endpoint | Auth | Caching | Description |
|---|---|---|---|---|
| `GET` | `/recipes` | Public | Cached (30s TTL) | List all recipes. |
| `GET` | `/recipes/<id>` | Public | Uncached | Get a single recipe by ID. |
| `POST` | `/recipes` | Bearer JWT | Invalidates cache | Create a new recipe. |
| `PATCH` | `/recipes/<id>` | Bearer JWT (owner/admin) | Invalidates cache | Update an existing recipe. |
| `DELETE` | `/recipes/<id>` | Bearer JWT (owner/admin) | Invalidates cache | Delete a recipe. |

## Caching Strategy

- **`GET /recipes`** uses `@cache.cached(timeout=30, key_prefix="recipes_list")` to reduce repeated database reads.
- **Write invalidation:** `POST /recipes`, `PATCH /recipes/<id>`, and `DELETE /recipes/<id>` call `cache.delete("recipes_list")` immediately after a successful commit so subsequent `GET /recipes` requests return fresh data.
- See [`NEVER_CACHE_ENDPOINTS.md`](./NEVER_CACHE_ENDPOINTS.md) for the full list of endpoints that must never be cached and why.

## Quick Verification (`curl`)

```bash
# 1. Login and copy the access_token
curl -s -X POST [http://127.0.0.1:5000/login](http://127.0.0.1:5000/login) \
  -H "Content-Type: application/json" \
  -d '{"username":"cacheuser2","password":"Password123!"}'

# 2. Test cold read -> warm read -> write -> fresh read
TOKEN="<paste_access_token_here>"

curl -s -w "\nTime: %{time_total}s\n" [http://127.0.0.1:5000/recipes](http://127.0.0.1:5000/recipes)
curl -s -w "\nTime: %{time_total}s\n" [http://127.0.0.1:5000/recipes](http://127.0.0.1:5000/recipes)

curl -s -X POST [http://127.0.0.1:5000/recipes](http://127.0.0.1:5000/recipes) \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Tacos","ingredients":["tortillas","beans","cheese"],"instructions":"Warm tortillas and assemble."}'

curl -s -w "\nTime: %{time_total}s\n" [http://127.0.0.1:5000/recipes](http://127.0.0.1:5000/recipes)
```
