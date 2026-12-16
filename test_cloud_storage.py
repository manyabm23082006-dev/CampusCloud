from campuscloud_auth import login_user
from cloud_file_manager import upload_file, list_files

print("===== CAMPUSCLOUD CLOUD STORAGE TEST =====")

email = input("Enter your email: ")
password = input("Enter your password: ")

success, user, message = login_user(email, password)

if not success:
    print("Login failed:", message)
    exit()

print("\nLogin successful!")

file_path = input("Enter the full path of the file to upload: ")

success, message = upload_file(user.id, file_path)

print("\nUpload result:", message)

if success:
    print("\n===== YOUR CLOUD FILES =====")

    files = list_files(user.id)

    for file in files:
        print("Filename:", file["filename"])
        print("File size:", file["file_size"], "bytes")
        print("File ID:", file["id"])
        print("--------------------------")