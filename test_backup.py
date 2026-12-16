from campuscloud_auth import login_user
from cloud_file_manager import list_files
from cloud_backup_manager import create_backup, list_backups

print("===== CAMPUSCLOUD BACKUP TEST =====")

email = input("Email: ")
password = input("Password: ")

success, user, message = login_user(email, password)

if not success:
    print("Login failed:", message)
    exit()

files = list_files(user.id)

if not files:
    print("No files available!")
    exit()

print("\nAvailable files:")

for i, file in enumerate(files, 1):
    print(f"{i}. {file['filename']}")

choice = int(input("\nSelect file to back up: "))

if choice < 1 or choice > len(files):
    print("Invalid selection!")
    exit()

selected = files[choice - 1]

success, message = create_backup(
    user.id,
    selected["id"]
)

print("\nBackup result:", message)

if success:
    print("\n===== BACKUP HISTORY =====")

    for backup in list_backups(user.id):
        print("Filename:", backup["original_filename"])
        print("Backup ID:", backup["id"])
        print("Created:", backup["created_at"])
        print("-------------------------")