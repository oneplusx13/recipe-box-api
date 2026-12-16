from app import app, create_test_user

with app.app_context():
    create_test_user("owner1", "owner1@example.com", "OwnerPass123!")
    create_test_user("attacker1", "attacker1@example.com", "AttackerPass123!")
