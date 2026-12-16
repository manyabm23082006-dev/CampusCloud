import uuid
import hashlib

from config import supabase

BUCKET = "campuscloud-files"


def create_backup(user_id, file_id):

    try:
        # Find the original file
        response = (
            supabase.table("files")
            .select("*")
            .eq("id", file_id)
            .eq("user_id", user_id)
            .execute()
        )

        if not response.data:
            return False, "File not found!"

        file_data = response.data[0]

        original_path = file_data["storage_path"]
        filename = file_data["filename"]

        # Download original file from cloud
        original = supabase.storage.from_(BUCKET).download(
            original_path
        )

        # Calculate SHA-256
        file_hash = hashlib.sha256(original).hexdigest()

        # Create backup path
        backup_path = (
            f"{user_id}/backups/{uuid.uuid4()}_{filename}"
        )

        # Upload backup to cloud
        supabase.storage.from_(BUCKET).upload(
            backup_path,
            original,
            {"content-type": "application/octet-stream"}
        )

        # Store backup information
        supabase.table("backups").insert({
            "user_id": user_id,
            "file_id": file_id,
            "original_filename": filename,
            "backup_storage_path": backup_path,
            "file_hash": file_hash,
            "file_size": len(original)
        }).execute()

        return True, "Cloud backup created successfully!"

    except Exception as e:
        return False, str(e)


def list_backups(user_id):

    try:
        response = (
            supabase.table("backups")
            .select("*")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .execute()
        )

        return response.data

    except Exception as e:
        print("Backup error:", e)
        return []