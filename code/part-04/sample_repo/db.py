# sample_repo/db.py
USERS = {
    "alice": {"name": "Alice", "password_hash": __import__("hashlib").sha256(b"secret").hexdigest()},
}

def get_user(username: str):
    """Fetch user record by username."""
    return USERS.get(username)
