
from file_manager import get_user_files

print("===== CAMPUSCLOUD FILE STORAGE =====")

username = input("Enter username: ")

files = get_user_files(username)

if files:

    for file in files:

        print("\nFilename:", file["filename"])
        print("Size:", file["file_size"], "bytes")
        print("Location:", file["filepath"])
        print("SHA-256:", file["file_hash"])

else:

    print("\nNo files uploaded yet.")
