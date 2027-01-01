from flask import Blueprint, jsonify, request

from .auth import verify_internal_token, verify_user_jwt
from .models import Recipe

recipes_bp = Blueprint("recipes", __name__)


@recipes_bp.route("/recipes", methods=["GET"])
def list_recipes():
    # 1. User JWT boundary
    payload = verify_user_jwt(request)
    if payload is None:
        return jsonify({"error": "invalid or missing user token"}), 401

    # 2. Internal service token boundary
    if not verify_internal_token(request):
        return jsonify({"error": "invalid or missing internal service token"}), 401

    # 3. Query only recipes owned by this user
    user_id = int(payload["sub"])
    recipes = Recipe.query.filter_by(owner_id=user_id).all()

    return (
        jsonify(
            {
                "ok": True,
                "user_id": user_id,
                "role": payload.get("role"),
                "recipes": [r.to_dict() for r in recipes],
            }
        ),
        200,
    )