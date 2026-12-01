from functools import wraps

from flask import jsonify, session

from .extensions import db
from .models import User


def current_user():
    uid = session.get("user_id")
    user = db.session.get(User, uid) if uid else None
    return user if user and user.is_active else None


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user():
            return jsonify(error="Please log in to continue."), 401
        return fn(*args, **kwargs)

    return wrapper


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = current_user()
        if not user:
            return jsonify(error="Please log in to continue."), 401
        if user.role != "admin":
            return jsonify(error="Only administrators can do this."), 403
        return fn(*args, **kwargs)

    return wrapper
