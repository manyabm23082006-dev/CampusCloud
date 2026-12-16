import hashlib
import os

from config import supabase

BUCKET = "campuscloud-files"


def restore_backup(user_id, backup_id, save_path):

    try:
        # Find backup record
        response = (
            supabase.table("backups")
            .select("*")
            .eq("id", backup_id)
            .eq("user_id", user_id)
            .execute()
        )

        if not response.data:
            return False, "Backup not found!"

        backup = response.data[0]

        # Download backup from cloud
        data = supabase.storage.from_(BUCKET).download(
            backup["backup_storage_path"]
        )

        # Verify backup integrity
        downloaded_hash = hashlib.sha256(data).hexdigest()

        if downloaded_hash != backup["file_hash"]:
            return False, "Backup integrity verification failed!"

        # Create destination folder
        os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)

        # Restore file
        with open(save_path, "wb") as file:
            file.write(data)

        return True, "File restored successfully!"

    except Exception as e:
        return False, str(e)