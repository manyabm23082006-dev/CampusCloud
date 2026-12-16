
from authentication import register_user, login_user

print("===== CAMPUSCLOUD AUTHENTICATION =====")

username = input("Enter username: ")
password = input("Enter password: ")

# Registration
success, message = register_user(username, password)

print("\nRegistration:", message)

# Login
if success:

    user = login_user(username, password)

    if user:
        print("Login successful!")
        print("Welcome,", user["username"])
        print("Role:", user["role"])

    else:
        print("Login failed.")

else:
    print("Try another username.")
