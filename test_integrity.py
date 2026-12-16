from integrity_checker import calculate_hash, verify_file

file_path = input("Enter the file path: ")

original_hash = calculate_hash(file_path)

print("\nOriginal SHA-256 Hash:")
print(original_hash)

success, message = verify_file(file_path, original_hash)

print("\nIntegrity Result:", message)