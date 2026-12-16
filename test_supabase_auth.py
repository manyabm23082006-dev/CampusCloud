from campuscloud_auth import register_user

email = input("Enter your email: ")
password = input("Enter a password: ")

success, message = register_user(email, password)

print("\nResult:", message)