import os
import uuid
import hashlib

from config import supabase

BUCKET = "campuscloud-files"


def upload_file(user_id, file_path):
    try:
        filename = os.path.basename(file_path)

        # Generate a unique cloud filename
        cloud_filename = f"{uuid.uuid4()}_{filename}"

        # Store the file inside the user's folder
        storage_path = f"{user_id}/{cloud_filename}"

        with open(file_path, "rb") as file:
            file_data = file.read()

        # Calculate SHA-256 hash
        file_hash = hashlib.sha256(file_data).hexdigest()

        # Upload to Supabase Storage
        supabase.storage.from_(BUCKET).upload(
            storage_path,
            file_data,
            {"content-type": "application/octet-stream"}
        )

        # Save file information in cloud database
        supabase.table("files").insert({
            "user_id": user_id,
            "filename": filename,
            "storage_path": storage_path,
            "file_size": len(file_data),
            "file_hash": file_hash
        }).execute()

        return True, "File uploaded successfully!"

    except Exception as e:
        return False, str(e)


def list_files(user_id):
    try:
        response = (
            supabase.table("files")
            .select("*")
            .eq("user_id", user_id)
            .execute()
        )

        return response.data

    except Exception as e:
        print("Error:", e)
        return []


def download_file(storage_path, save_path):
    try:
        response = supabase.storage.from_(BUCKET).download(
            storage_path
        )

        with open(save_path, "wb") as file:
            file.write(response)

        return True, "File downloaded successfully!"

    except Exception as e:
        return False, str(e)


def delete_file(user_id, file_id):
    try:
        # Find the file record
        response = (
            supabase.table("files")
            .select("*")
            .eq("id", file_id)
            .eq("user_id", user_id)
            .execute()
        )

        if not response.data:
            return False, "File not found."

        file_record = response.data[0]
        storage_path = file_record["storage_path"]

        # Delete from cloud storage
        supabase.storage.from_(BUCKET).remove([storage_path])

        # Delete database record
        supabase.table("files").delete().eq(
            "id", file_id
        ).eq("user_id", user_id).execute()

        return True, "File deleted successfully!"

    except Exception as e:
        return False, str(e)