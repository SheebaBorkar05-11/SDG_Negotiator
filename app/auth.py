"""
Authentication: password hashing with bcrypt, opaque session tokens
stored in SQLite (not JWT - simpler to reason about for this project).
"""

import bcrypt
from fastapi import Header, HTTPException
from app.database import (
    create_user,
    get_user_by_username,
    create_session,
    get_username_for_token,
    delete_session,
)


def register(username: str, password: str) -> str:
    username = username.strip().lower()
    if len(username) < 3:
        raise HTTPException(status_code=400, detail="Username must be at least 3 characters.")
    if len(password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters.")
    if get_user_by_username(username):
        raise HTTPException(status_code=409, detail="That username is already taken.")

    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    create_user(username, password_hash)
    return create_session(username)


def login(username: str, password: str) -> str:
    username = username.strip().lower()
    user = get_user_by_username(username)
    if not user or not bcrypt.checkpw(password.encode("utf-8"), user["password_hash"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password.")
    return create_session(username)


def logout(token: str) -> None:
    delete_session(token)


def get_current_username(authorization: str = Header(default=None)) -> str:
    """
    FastAPI dependency: reads 'Authorization: Bearer <token>' and returns
    the logged-in username, or raises 401 if the token is missing/invalid.
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not logged in.")
    token = authorization.removeprefix("Bearer ").strip()
    username = get_username_for_token(token)
    if not username:
        raise HTTPException(status_code=401, detail="Session expired. Please log in again.")
    return username
