# sample_repo/app.py
from auth import validate_user
from db import get_user

def login(username, password):
    """Login endpoint handler."""
    user = get_user(username)
    if not user:
        return {"ok": False, "error": "user not found"}
    if not validate_user(user, password):
        return {"ok": False, "error": "invalid password"}
    return {"ok": True, "user": user["name"]}
