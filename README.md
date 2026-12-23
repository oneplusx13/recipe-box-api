# Recipe Box API

A modular RESTful API for managing recipes and user accounts, built with Python, Flask, and SQLite. It uses JWT authentication (`python-jose` HS256), role-based ownership authorization, and a layered application-factory architecture.

---

## Project Structure

```text
recipe-box-api/
├── app/
│   ├── __init__.py           # App factory (create_app) and blueprint registration
│   ├── config.py             # Config classes (Development, Testing, Production, CONFIG_MAP)
│   ├── db.py                 # SQLite connection lifecycle (get_db) and schema init (init_db)
│   ├── models.py             # Data access layer for recipe SQL queries
│   ├── routes_auth.py        # Auth blueprint (auth_bp): /register, /login
│   ├── routes_recipes.py     # Recipes blueprint (recipes_bp): /recipes CRUD endpoints
│   └── services/
│       ├── auth_service.py   # User registration, login, and token_required decorator
│       └── recipe_service.py # Business rules, ownership checks, and recipe_to_dict
├── verify_plan.py            # Standalone contract verification script (uses test_recipes.db)
├── recipes.db                # Development SQLite database (auto-initialized)
└── README.md
```

---

## Features

- **Application Factory & Environment Config:** `create_app(config_name)` loads settings from `CONFIG_MAP` (`development`, `testing`, or `production`). Production mode requires `JWT_SECRET` in the environment and raises a `RuntimeError` if missing.
- **Modular Routing with Blueprints:** Auth and recipe endpoints are split into `auth_bp` and `recipes_bp` with `url_prefix=""`.
- **Layered Architecture:**
  - **Routes** (`routes_auth.py`, `routes_recipes.py`) handle HTTP requests, status codes, and JSON serialization.
  - **Services** (`services/auth_service.py`, `services/recipe_service.py`) enforce business rules, auth, ownership checks, and data shaping.
  - **Models** (`models.py`) isolate raw SQLite queries from HTTP handlers.
- **Authentication & Authorization:**
  - Passwords hashed with Werkzeug (`pbkdf2:sha256`).
  - Bearer JWT tokens issued on `/login` containing `sub` (user ID), `role`, `iat`, and `exp` (Unix timestamps).
  - `GET /recipes` returns only the authenticated user's recipes.
  - Modifying or deleting a recipe requires either the recipe owner or an `admin` role (`403 Forbidden` otherwise).

---

## Setup & Installation

1. **Create and activate a virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies**
   ```bash
   pip install flask python-jose werkzeug
   ```

3. **Run in development mode**
   ```bash
   flask --app "app:create_app('development')" run --debug
   ```
   Database tables (`users` and `recipes`) are automatically created via `init_db(app)` using `CREATE TABLE IF NOT EXISTS`.

4. **Run contract verification tests**
   ```bash
   python3 verify_plan.py
   ```
   Resets and runs against `test_recipes.db`, keeping `recipes.db` untouched.

5. **Run in production mode**
   Export `JWT_SECRET` before starting the app:
   ```bash
   export JWT_SECRET="your-strong-random-secret"
   flask --app "app:create_app('production')" run
   ```

---

## Configuration

| Environment | Class | Database | `JWT_SECRET` |
|---|---|---|---|
| `development` | `DevelopmentConfig` | `recipes.db` | `"dev-secret-change-me"` |
| `testing` | `TestingConfig` | `test_recipes.db` | `"test-secret-change-me"` |
| `production` | `ProductionConfig` | `prod_recipes.db` | Required from `os.environ["JWT_SECRET"]` |

---

## API Endpoints

### Health Check
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/` | No | Returns API status message |

### Auth & Users
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/register` | No | Create a new user (`username`, `email`, `password`) |
| `POST` | `/login` | No | Authenticate and receive a Bearer JWT |

### Recipes
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/recipes` | Bearer JWT | List recipes owned by the logged-in user |
| `GET` | `/recipes/owner/<owner_id>` | No | List all recipes for a specific owner ID |
| `GET` | `/recipes/<id>` | No | Get a single recipe by ID |
| `POST` | `/recipes` | Bearer JWT | Create a new recipe (assigns `owner_id` from token) |
| `PATCH` | `/recipes/<id>` | Bearer JWT | Update a recipe (owner or `admin` only) |
| `DELETE` | `/recipes/<id>` | Bearer JWT | Delete a recipe (owner or `admin` only) |

---

## Quick Test Examples (`curl`)

**1. Register a user**
```bash
curl -X POST [http://127.0.0.1:5000/register](http://127.0.0.1:5000/register) \
  -H "Content-Type: application/json" \
  -d '{"username": "user1", "email": "user1@example.com", "password": "password123"}'
```

**2. Log in and grab the JWT**
```bash
curl -X POST [http://127.0.0.1:5000/login](http://127.0.0.1:5000/login) \
  -H "Content-Type: application/json" \
  -d '{"username": "user1", "password": "password123"}'
```

**3. Create a recipe**
```bash
curl -X POST [http://127.0.0.1:5000/recipes](http://127.0.0.1:5000/recipes) \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Grilled Cheese", "ingredients": ["bread", "cheddar", "butter"], "instructions": "Toast until golden."}'
```

**4. List your recipes**
```bash
curl [http://127.0.0.1:5000/recipes](http://127.0.0.1:5000/recipes) \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

**5. Update a recipe**
```bash
curl -X PATCH [http://127.0.0.1:5000/recipes/1](http://127.0.0.1:5000/recipes/1) \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Classic Grilled Cheese"}'
```
