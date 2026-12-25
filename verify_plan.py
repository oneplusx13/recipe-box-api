import os
from app import create_app

# Ensure tests run against the testing config / fresh test_recipes.db
os.environ["FLASK_ENV"] = "testing"

app = create_app("testing")
client = app.test_client()

passed = 0
total = 7

# 1. POST /register
res = client.post(
    "/register",
    json={
        "username": "planuser1",
        "email": "planuser1@example.com",
        "password": "password123",
    },
)
body = res.get_json()
ok = res.status_code == 201 and body.get("username") == "planuser1"
print(f"POST /register — expected 201, got {res.status_code}, body {'OK' if ok else 'differs'}")
if ok:
    passed += 1

# 2. POST /login
res = client.post(
    "/login",
    json={"username": "planuser1", "password": "password123"},
)
body = res.get_json()
token = body.get("access_token")
user_id = body.get("user", {}).get("id")
ok = res.status_code == 200 and bool(token) and user_id == 1
print(f"POST /login — expected 200, got {res.status_code}, body {'OK' if ok else 'differs'}")
if ok:
    passed += 1

headers = {"Authorization": f"Bearer {token}"}

# 3. POST /recipes
res = client.post(
    "/recipes",
    headers=headers,
    json={
        "title": "Plan Pasta",
        "ingredients": ["pasta", "tomato sauce"],
        "instructions": "Boil and mix.",
    },
)
body = res.get_json()
ok = res.status_code == 201 and body.get("user_id") == user_id
print(f"POST /recipes — expected 201, got {res.status_code}, body {'OK' if ok else 'differs'}")
if ok:
    passed += 1

recipe_id = body.get("id", 1)

# 4. GET /recipes
res = client.get("/recipes", headers=headers)
body = res.get_json()
ok = (
    res.status_code == 200
    and isinstance(body, list)
    and len(body) >= 1
    and body[0].get("user_id") == user_id
)
print(f"GET /recipes — expected 200, got {res.status_code}, body {'OK' if ok else 'differs'}")
if ok:
    passed += 1

# 5. GET /recipes/owner/1
res = client.get(f"/recipes/owner/{user_id}", headers=headers)
body = res.get_json()
ok = (
    res.status_code == 200
    and isinstance(body, list)
    and len(body) >= 1
    and body[0].get("user_id") == user_id
)
print(f"GET /recipes/owner/{user_id} — expected 200, got {res.status_code}, body {'OK' if ok else 'differs'}")
if ok:
    passed += 1

# 6. PATCH /recipes/1
res = client.patch(
    f"/recipes/{recipe_id}",
    headers=headers,
    json={"title": "Updated Plan Pasta"},
)
body = res.get_json()
ok = (
    res.status_code == 200
    and body.get("title") == "Updated Plan Pasta"
    and body.get("user_id") == user_id
)
print(f"PATCH /recipes/{recipe_id} — expected 200, got {res.status_code}, body {'OK' if ok else 'differs'}")
if ok:
    passed += 1

# 7. DELETE /recipes/1
res = client.delete(f"/recipes/{recipe_id}", headers=headers)
body = res.get_json()
ok = res.status_code == 200 and body is not None
print(f"DELETE /recipes/{recipe_id} — expected 200, got {res.status_code}, body {'OK' if ok else 'differs'}")
if ok:
    passed += 1

print(f"\nResult: {passed}/{total} passed")
