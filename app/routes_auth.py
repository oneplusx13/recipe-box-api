from flask import Blueprint, jsonify, request

from .services.auth_service import login_user, register_user

auth_bp = Blueprint("auth", __name__, url_prefix="")


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""

    result_body, status = register_user(username, email, password)
    return jsonify(result_body), status


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    result_body, status = login_user(username, password)
    return jsonify(result_body), status