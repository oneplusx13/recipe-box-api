from password_utils import hash_password, verify_password

password = "SuperFakePass123!"

hash_value = hash_password(password)
print("HASH:", hash_value)

print("Correct password check:", verify_password(hash_value, "SuperFakePass123!"))
print("Wrong password check:", verify_password(hash_value, "TotallyWrong456!"))
