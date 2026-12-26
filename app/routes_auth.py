from flask import Blueprint, jsonify, request

from .extensions import limiter
from .services.auth_service import login_user, register_user

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
@limiter.limit("5 per minute")
def register():
    data = request.get_json() or {}
    payload, status = register_user(
        data.get("username"),
        data.get("email"),
        data.get("password"),
    )
    return jsonify(payload), status


@auth_bp.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():
    data = request.get_json() or {}
    payload, status = login_user(
        data.get("username"),
        data.get("password"),
    )
    return jsonify(payload), status