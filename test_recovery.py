from campuscloud_auth import login_user
from cloud_backup_manager import list_backups
from cloud_recovery import restore_backup

print("===== CAMPUSCLOUD RECOVERY TEST =====")

email = input("Email: ")
password = input("Password: ")

success, user, message = login_user(email, password)

if not success:
    print("Login failed:", message)
    exit()

backups = list_backups(user.id)

if not backups:
    print("No backups available!")
    exit()

print("\nAvailable backups:")

for i, backup in enumerate(backups, 1):
    print(f"{i}. {backup['original_filename']} - {backup['created_at']}")

choice = int(input("\nSelect backup to restore: "))

if choice < 1 or choice > len(backups):
    print("Invalid selection!")
    exit()

selected = backups[choice - 1]

save_path = input("Enter destination path: ")

success, message = restore_backup(
    user.id,
    selected["id"],
    save_path
)

print("\nRecovery result:", message)

if success:
    print("Restored to:", save_path)