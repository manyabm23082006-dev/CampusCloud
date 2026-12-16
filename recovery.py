
import os
import shutil
import uuid

from database import get_connection

from file_manager import (
    calculate_hash,
    get_user_storage_dir
)


# Restore file from backup
def restore_backup(backup_id, username):

    conn = get_connection()
    cursor = conn.cursor()

    # Find backup belonging to the logged-in user
    cursor.execute("""
        SELECT * FROM backups
        WHERE id = ?
        AND username = ?
        AND status = 'SUCCESS'
    """, (backup_id, username))

    backup = cursor.fetchone()

    conn.close()

    if not backup:

        return False, "Backup not found."

    backup_path = backup["backup_path"]

    # Check whether backup exists
    if not os.path.isfile(backup_path):

        return False, "Backup file is missing."

    restore_path = None

    try:

        # Verify backup integrity
        current_hash = calculate_hash(backup_path)

        if current_hash != backup["file_hash"]:

            return False, "Backup integrity verification failed."

        # Get user's storage directory
        user_folder = get_user_storage_dir(username)

        filename = os.path.basename(backup["filename"])

        # Generate unique restored filename
        unique_name = (
            uuid.uuid4().hex + "_" + filename
        )

        restore_path = os.path.join(
            user_folder,
            unique_name
        )

        # Restore backup file
        shutil.copy2(
            backup_path,
            restore_path
        )

        # Verify restored file
        restored_hash = calculate_hash(restore_path)

        if restored_hash != backup["file_hash"]:

            os.remove(restore_path)

            return False, "Restored file verification failed."

        # Get restored file size
        file_size = os.path.getsize(restore_path)

        # Register restored file in database
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO files
            (username, filename, filepath, file_size, file_hash)

            VALUES (?, ?, ?, ?, ?)
        """, (
            username,
            filename,
            restore_path,
            file_size,
            restored_hash
        ))

        conn.commit()
        conn.close()

        return True, "File successfully recovered!"

    except Exception as e:

        if restore_path and os.path.exists(restore_path):
            os.remove(restore_path)

        return False, f"Recovery failed: {str(e)}"
