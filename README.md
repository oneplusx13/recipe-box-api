# Recipe Box API

A Python Flask REST API split into two decoupled services: a **recipes service** (port `5000`, `recipes.db`) and a standalone **users/auth microservice** (port `5001`, `users.db`). Authentication is handled via HS256 JWTs (`python-jose`) issued by the users service, and the recipes service enforces ownership using `owner_id` and token claims without querying the users database directly.

---

## Architecture

| Service | Entry Point | Port | Database | Migrations |
| :--- | :--- | :--- | :--- | :--- |
| **Recipes API** (Main App) | `wsgi.py` / `app` | `5000` | `instance/recipes.db` | `migrations/` |
| **Users Service** (Auth) | `app.services.users:create_app` | `5001` | `instance/users.db` | `app/services/users/migrations/` |

### Project Layout

```text
recipe-box-api/
├── app/
│   ├── config.py                    # Main app config (recipes.db)
│   ├── extensions.py                # Main app SQLAlchemy & Migrate instances
│   ├── routes_recipes.py            # Recipe CRUD, caching & ownership checks
│   └── services/
│       ├── auth_service.py          # Legacy auth module (being retired)
│       ├── recipe_service.py        # Recipe business logic
│       └── users/                   # Standalone Users Microservice
│           ├── __init__.py          # create_app(), UsersConfig, /health
│           ├── extensions.py        # Isolated db & migrate instances
│           ├── models.py            # User model (id, email, password_hash, role)
│           ├── routes.py            # users_bp (/register, /login)
│           └── migrations/          # Dedicated Alembic migrations for users.db
├── instance/
│   ├── recipes.db
│   └── users.db
├── migrations/                      # Main app migrations
├── NEVER_CACHE_ENDPOINTS.md
└── wsgi.py
```

---

## Setup & Database Migrations

Activate your virtual environment from the project root:

```bash
source venv/bin/activate
```

### Environment Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `SECRET_KEY` | `dev-secret-key` | Flask session/signing secret |
| `JWT_SECRET` | `dev-jwt-secret` | Shared HS256 secret used by both services |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `USERS_DATABASE_URL` | `sqlite:///users.db` | SQLAlchemy URI for the users service |
| `SLOW_SERVICE_URL` | *(configured in app)* | Upstream endpoint used by `/multi-recipes` |

### Users Service Migrations (`users.db`)

You do **not** need the server running to apply migrations:

```bash
# Run only once if not already initialized
flask --app app.services.users:create_app db init -d app/services/users/migrations

# Generate and apply migrations
flask --app app.services.users:create_app db migrate -m "describe change" -d app/services/users/migrations
flask --app app.services.users:create_app db upgrade -d app/services/users/migrations
```

### Main App Migrations (`recipes.db`)

```bash
flask db upgrade
```

---

## Running Both Services

Run each service in its own terminal tab (with `venv` active):

**Terminal 1 — Users Service (port `5001`):**
```bash
flask --app app.services.users:create_app run --port 5001 --debug
```

**Terminal 2 — Recipes Service (port `5000`):**
```bash
flask run --port 5000 --debug
```

---

## Endpoints

### Users Service (`http://127.0.0.1:5001`)

| Method | Path | Description | Auth |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Service health check (`{"service": "users", "status": "ok"}`) | None |
| `POST` | `/register` | Create a new user in `users.db` (`pbkdf2:sha256` password hash) | None |
| `POST` | `/login` | Verify credentials and issue a Bearer HS256 JWT (`sub`, `role`, `exp`) | None |

### Recipes Service (`http://127.0.0.1:5000`)

| Method | Path | Description | Auth |
| :--- | :--- | :--- | :--- |
| `GET` | `/recipes` | List recipes (supports caching where applicable) | None |
| `GET` | `/recipes/<id>` | Fetch a single recipe | None |
| `POST` | `/recipes` | Create a recipe and record `owner_id` from JWT `sub` | Bearer JWT |
| `PATCH` | `/recipes/<id>` | Update a recipe (`owner_id == token sub` or `role == "admin"`) | Bearer JWT |
| `DELETE` | `/recipes/<id>` | Delete a recipe (`owner_id == token sub` or `role == "admin"`) | Bearer JWT |
| `GET` | `/multi-recipes` | Fetch multiple recipe/upstream items sequentially or concurrently via `asyncio` + `httpx.AsyncClient` with uniform timeout/error handling | None |

---

## Quick Verification (`curl`)

### 1. Check users service health
```bash
curl -i http://127.0.0.1:5001/health
```

### 2. Register a user
```bash
curl -i -X POST http://127.0.0.1:5001/register \
  -H "Content-Type: application/json" \
  -d '{"email": "testuser1@example.com", "password": "password123"}'
```

### 3. Log in and retrieve a JWT
```bash
curl -i -X POST http://127.0.0.1:5001/login \
  -H "Content-Type: application/json" \
  -d '{"email": "testuser1@example.com", "password": "password123"}'
```

Use the returned `access_token` in requests to protected recipe routes:

```bash
curl -i -X POST http://127.0.0.1:5000/recipes \
  -H "Authorization: Bearer <YOUR_ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Pasta", "ingredients": ["pasta", "sauce"]}'
```

---

## Authorization Model

- **Authentication (`401 Unauthorized`):** Returned when a Bearer token is missing, expired, or fails signature verification.
- **Authorization (`403 Forbidden`):** Returned on `PATCH`/`DELETE` when the token is valid, but `recipe.owner_id != int(token["sub"])` and `token["role"] != "admin"`.
- No cross-database joins or SQLAlchemy relationships link `recipes.db` and `users.db`.

## Caching Policy

See `NEVER_CACHE_ENDPOINTS.md` for endpoints excluded from response caching. Write operations invalidate relevant cached entries automatically.