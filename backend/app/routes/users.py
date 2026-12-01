from flask import Blueprint, jsonify, request

from ..extensions import db
from ..models import User
from ..utils import admin_required, current_user
from .auth import EMAIL_RE

bp = Blueprint("users", __name__, url_prefix="/api/users")


@bp.get("")
@admin_required
def list_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify(users=[u.to_dict() for u in users])


@bp.post("")
@admin_required
def create_user():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    role = data.get("role", "member")
    if not name or not EMAIL_RE.match(email) or len(data.get("password") or "") < 6:
        return jsonify(error="Name, a valid email and a password of 6+ characters are required."), 400
    if role not in ("member", "admin"):
        return jsonify(error="Role must be member or admin."), 400
    if User.query.filter_by(email=email).first():
        return jsonify(error="An account with this email already exists."), 409
    user = User(name=name, email=email, role=role)
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()
    return jsonify(user=user.to_dict()), 201


@bp.patch("/<int:user_id>")
@admin_required
def update_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify(error="User not found."), 404
    data = request.get_json(silent=True) or {}
    me = current_user()

    if user.id == me.id and (data.get("role", "admin") != "admin" or data.get("is_active", True) is False):
        return jsonify(error="You cannot demote or deactivate your own account."), 400
    if "role" in data:
        if data["role"] not in ("member", "admin"):
            return jsonify(error="Role must be member or admin."), 400
        user.role = data["role"]
    if "is_active" in data:
        user.is_active = bool(data["is_active"])
    db.session.commit()
    return jsonify(user=user.to_dict())
