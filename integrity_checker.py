import hashlib


def calculate_hash(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def verify_file(file_path, original_hash):

    downloaded_hash = calculate_hash(file_path)

    if downloaded_hash == original_hash:
        return True, "File integrity verified! File is unchanged."

    else:
        return False, "WARNING! File has been modified or corrupted."