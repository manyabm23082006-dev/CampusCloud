
import sqlite3
import hashlib
import secrets

from database import get_connection


# Secure password hashing
def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        600000
    )

    return salt + ":" + hashed.hex()


# Verify password
def verify_password(password, stored_password):

    salt, stored_hash = stored_password.split(":")

    new_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        600000
    )

    return secrets.compare_digest(
        new_hash.hex(),
        stored_hash
    )


# Register a new user
def register_user(username, password, role="user"):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        hashed_password = hash_password(password)

        cursor.execute("""
            INSERT INTO users (username, password, role)
            VALUES (?, ?, ?)
        """, (username, hashed_password, role))

        conn.commit()

        return True, "Registration successful!"

    except sqlite3.IntegrityError:

        return False, "Username already exists."

    finally:
        conn.close()


# Authenticate user
def login_user(username, password):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    )

    user = cursor.fetchone()

    conn.close()

    if user and verify_password(password, user["password"]):

        return {
            "id": user["id"],
            "username": user["username"],
            "role": user["role"]
        }

    return None


# Record user activity
def log_activity(username, activity):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO activity_logs (username, activity)
        VALUES (?, ?)
    """, (username, activity))

    conn.commit()
    conn.close()
