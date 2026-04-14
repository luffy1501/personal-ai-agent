# backend/app/memory/user_store.py
"""
Simple file-based user store.
Passwords are stored as bcrypt hashes - never plain text.
"""
import json
import os
import uuid
import bcrypt
from pathlib import Path
from typing import Optional, Dict

USERS_FILE = Path(__file__).parent.parent.parent / "users.json"


def _hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


#  Internal helpers 

def _load_users() -> Dict:
    if not USERS_FILE.exists():
        return {}
    with open(USERS_FILE, "r") as f:
        return json.load(f)


def _save_users(users: Dict):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)


#  Public API 

def user_exists(username: str) -> bool:
    return username.lower() in _load_users()


def create_user(username: str, password: str, display_name: str = "") -> Dict:
    """
    Create a new user. Returns the user dict (without password hash).
    Raises ValueError if the username is already taken.
    """
    users = _load_users()
    key = username.lower()
    if key in users:
        raise ValueError(f"Username '{username}' is already taken.")

    user_id = f"user_{uuid.uuid4().hex[:10]}"
    hashed = _hash_password(password)

    users[key] = {
        "user_id": user_id,
        "username": username,
        "display_name": display_name or username,
        "hashed_password": hashed,
    }
    _save_users(users)

    return {k: v for k, v in users[key].items() if k != "hashed_password"}


def authenticate_user(username: str, password: str) -> Optional[Dict]:
    """
    Verify credentials. Returns user info dict (without hash) on success, None on failure.
    """
    users = _load_users()
    key = username.lower()
    user = users.get(key)
    if not user:
        return None
    if not _verify_password(password, user["hashed_password"]):
        return None
    return {k: v for k, v in user.items() if k != "hashed_password"}


def get_user_by_id(user_id: str) -> Optional[Dict]:
    """Look up a user by their user_id."""
    users = _load_users()
    for user in users.values():
        if user["user_id"] == user_id:
            return {k: v for k, v in user.items() if k != "hashed_password"}
    return None
