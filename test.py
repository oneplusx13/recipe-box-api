from app import create_app

app = create_app("testing")
client = app.test_client()

print("GET /:", client.get("/").status_code)

reg = client.post(
    "/register",
    json={"username": "smokeuser", "email": "smoke@example.com", "password": "password123"},
)
print("POST /register:", reg.status_code, reg.get_json())

log = client.post(
    "/login",
    json={"username": "smokeuser", "password": "password123"},
)
print("POST /login:", log.status_code, "has_token:", "access_token" in log.get_json())
