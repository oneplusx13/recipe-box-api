import os
from app import create_app

if os.path.exists("test_recipes.db"):
    os.remove("test_recipes.db")

app = create_app("testing")
client = app.test_client()

results = []

# 1. POST /register -> 201
res = client.post(
    "/register",
    json={"username": "planuser1", "email": "planuser1@example.com", "password": "password123"},
)
body = res.get_json() or {}
results.append(("POST /register", 201, res.status_code, res.status_code == 201 and body.get("username") == "planuser1"))

# 2. POST /login -> 200 + token
res = client.post("/login", json={"username": "planuser1", "password": "password123"})
body = res.get_json() or {}
token = body.get("access_token")
user_id = (body.get("user") or {}).get("id")
results.append(("POST /login", 200, res.status_code, res.status_code == 200 and bool(token)))

headers = {"Authorization": f"Bearer {token}"}

# 3. POST /recipes -> 201
res = client.post(
    "/recipes",
    headers=headers,
    json={"title": "Plan Test Pasta", "ingredients": ["pasta", "sauce"], "instructions": "Boil and mix."},
)
body = res.get_json() or {}
recipe_id = body.get("id")
results.append(("POST /recipes", 201, res.status_code, res.status_code == 201 and body.get("title") == "Plan Test Pasta"))

# 4. GET /recipes -> 200, only logged-in user's recipes
res = client.get("/recipes", headers=headers)
body = res.get_json()
ok = res.status_code == 200 and isinstance(body, list) and all(r.get("owner_id") == user_id for r in body)
results.append(("GET /recipes", 200, res.status_code, ok))

# 5. GET /recipes/owner/<id> -> 200
res = client.get(f"/recipes/owner/{user_id}")
body = res.get_json()
results.append((f"GET /recipes/owner/{user_id}", 200, res.status_code, res.status_code == 200 and len(body) == 1))

# 6. PATCH /recipes/<id> -> 200
res = client.patch(f"/recipes/{recipe_id}", headers=headers, json={"title": "Updated Pasta"})
body = res.get_json() or {}
results.append((f"PATCH /recipes/{recipe_id}", 200, res.status_code, res.status_code == 200 and body.get("title") == "Updated Pasta"))

# 7. DELETE /recipes/<id> -> 200
res = client.delete(f"/recipes/{recipe_id}", headers=headers)
results.append((f"DELETE /recipes/{recipe_id}", 200, res.status_code, res.status_code == 200))

passed = sum(1 for _, _, _, ok in results if ok)
for name, expected, actual, ok in results:
    print(f"{name} — expected {expected}, got {actual}, body {'OK' if ok else 'differs'}")

print(f"\nResult: {passed}/{len(results)} passed")
