# Never-Cache Endpoints

Endpoints that must **never** be cached because they either mutate state, issue fresh authentication tokens, or return private user-specific data.

## Authentication & Users

### `POST /register`
**Reason:** Creates a new user account in the database. Must always run and return the result for that specific registration attempt.

### `POST /login`
**Reason:** Verifies credentials against current database state and issues a fresh, user-specific JWT. Caching this would bypass authentication or expose another user's token.

### `GET /me` (future / current-user endpoint)
**Reason:** Returns private data tied to the logged-in user's JWT. Never share a cache across users—if ever cached, it would require strict per-user cache keys.

## Recipe Write Operations

### `POST /recipes`
**Reason:** Inserts a new recipe row. Never cache the write itself; instead, invalidate `recipes_list` so subsequent `GET /recipes` calls return fresh data.

### `PATCH /recipes/<id>`
**Reason:** Updates an existing recipe and enforces ownership/role checks. Must always run, then invalidate `recipes_list` (and any per-recipe cache key if added later).

### `DELETE /recipes/<id>`
**Reason:** Deletes an existing recipe and enforces ownership/role checks. Must always run, then invalidate `recipes_list` (and any per-recipe cache key if added later).
