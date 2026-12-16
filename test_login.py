from campuscloud_auth import login_user

email = input("Enter your email: ")
password = input("Enter your password: ")

success, user, message = login_user(email, password)

print("\nResult:", message)

if success:
    print("User ID:", user.id)