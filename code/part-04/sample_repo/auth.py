# sample_repo/auth.py
import hashlib

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def validate_user(user: dict, password: str) -> bool:
    """Validate password against stored hash."""
    return user.get("password_hash") == hash_password(password)
