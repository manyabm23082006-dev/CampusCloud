
import os
import hashlib
import uuid

from database import get_connection


# Base directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

STORAGE_DIR = os.path.join(BASE_DIR, "storage")

os.makedirs(STORAGE_DIR, exist_ok=True)


# Generate a safe storage folder for each user
def get_user_storage_dir(username):

    user_id = hashlib.sha256(
        username.encode("utf-8")
    ).hexdigest()

    user_folder = os.path.join(STORAGE_DIR, user_id)

    os.makedirs(user_folder, exist_ok=True)

    return user_folder


# Calculate SHA-256 hash
def calculate_hash(filepath):

    sha256 = hashlib.sha256()

    with open(filepath, "rb") as file:

        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


# Upload file
def upload_file(username, uploaded_file):

    filename = os.path.basename(uploaded_file.name)

    if not filename or filename in (".", ".."):
        raise ValueError("Invalid filename.")

    user_folder = get_user_storage_dir(username)

    # Generate unique filename
    unique_name = (
        uuid.uuid4().hex + "_" + filename
    )

    filepath = os.path.join(
        user_folder,
        unique_name
    )

    try:

        # Save uploaded file
        with open(filepath, "wb") as file:

            file.write(uploaded_file.getbuffer())

        # Calculate file details
        file_size = os.path.getsize(filepath)

        file_hash = calculate_hash(filepath)

        # Store file information in database
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO files
            (username, filename, filepath, file_size, file_hash)

            VALUES (?, ?, ?, ?, ?)
        """, (
            username,
            filename,
            filepath,
            file_size,
            file_hash
        ))

        conn.commit()
        conn.close()

        return True

    except Exception:

        if os.path.exists(filepath):
            os.remove(filepath)

        raise


# Retrieve user's files
def get_user_files(username):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM files
        WHERE username = ?
        ORDER BY upload_date DESC
    """, (username,))

    files = cursor.fetchall()

    conn.close()

    return files


# Verify file integrity
def verify_file(filepath, original_hash):

    if not os.path.isfile(filepath):
        return False

    current_hash = calculate_hash(filepath)

    return current_hash == original_hash


# Delete file from primary storage
def delete_file(file_id, username):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT filepath FROM files
        WHERE id = ? AND username = ?
    """, (file_id, username))

    result = cursor.fetchone()

    if not result:
        conn.close()
        return False

    filepath = result["filepath"]

    try:

        # Delete original file
        if os.path.isfile(filepath):
            os.remove(filepath)

        cursor.execute("""
            DELETE FROM files
            WHERE id = ? AND username = ?
        """, (file_id, username))

        conn.commit()

        return True

    except Exception:

        return False

    finally:

        conn.close()
