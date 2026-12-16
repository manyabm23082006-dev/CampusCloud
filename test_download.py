import os

from campuscloud_auth import login_user
from cloud_file_manager import list_files, download_file

print("===== CAMPUSCLOUD DOWNLOAD TEST =====")

email = input("Enter your email: ")
password = input("Enter your password: ")

success, user, message = login_user(email, password)

if not success:
    print("Login failed:", message)
    exit()

print("\nLogin successful!")

files = list_files(user.id)

if not files:
    print("No files found!")
    exit()

print("\n===== AVAILABLE CLOUD FILES =====")

for index, file in enumerate(files, start=1):
    print(f"{index}. {file['filename']} ({file['file_size']} bytes)")

choice = int(input("\nEnter the file number to download: "))

if choice < 1 or choice > len(files):
    print("Invalid selection!")
    exit()

selected_file = files[choice - 1]

download_folder = "downloads"
os.makedirs(download_folder, exist_ok=True)

save_path = os.path.join(
    download_folder,
    selected_file["filename"]
)

success, message = download_file(
    selected_file["storage_path"],
    save_path
)

print("\nDownload result:", message)

if success:
    print("Saved at:", os.path.abspath(save_path))