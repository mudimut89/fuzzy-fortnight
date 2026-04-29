"""auth.py — Authentication helpers and decorators."""

from functools import wraps
from flask import session, redirect, url_for, request
from werkzeug.security import generate_password_hash, check_password_hash
from models_db import get_user_by_id


def hash_password(plain: str) -> str:
    return generate_password_hash(plain)


def check_password(plain: str, hashed: str) -> bool:
    return check_password_hash(hashed, plain)


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login", next=request.path))
        return f(*args, **kwargs)
    return decorated


def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return get_user_by_id(user_id)
