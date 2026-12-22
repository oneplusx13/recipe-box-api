[ ] POST /register with new username → 201, user created
[ ] POST /login with correct creds → 200, returns token
[ ] GET /recipes → 200, returns list of recipes for logged-in user
[ ] POST /recipes with valid body and token → 201, recipe created

Target package layout (planned):

app/
  auth/      - login, registration, JWT/decorators
  recipes/   - recipe routes: create, list, get, update, delete
  db/        - database connection, cursor, commits, helpers
