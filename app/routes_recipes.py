from flask import Blueprint, g, jsonify, request

from app.extensions import cache
from app.services.auth_service import token_required
from app.services.recipe_service import (
    create_recipe_service,
    delete_recipe_service,
    get_recipe_service,
    list_recipes_by_owner_service,
    list_recipes_service,
    update_recipe_service,
)

recipes_bp = Blueprint("recipes", __name__)


@recipes_bp.route("/recipes", methods=["GET"])
@cache.cached(timeout=30)
def list_recipes():
    recipes, error = list_recipes_service()
    if error:
        message, status = error
        return jsonify({"error": message}), status
    return jsonify(recipes), 200


@recipes_bp.route("/recipes/owner/<int:owner_id>", methods=["GET"])
@token_required
def get_recipes_by_owner(owner_id):
    recipes, error = list_recipes_by_owner_service(owner_id)
    if error:
        message, status = error
        return jsonify({"error": message}), status
    return jsonify(recipes), 200


@recipes_bp.route("/recipes", methods=["POST"])
@token_required
def create_recipe():
    data = request.get_json() or {}
    recipe, error = create_recipe_service(data, g.user_id)
    if error:
        message, status = error
        return jsonify({"error": message}), status
    return jsonify(recipe), 201


@recipes_bp.route("/recipes/<int:recipe_id>", methods=["GET"])
@token_required
def get_recipe(recipe_id):
    recipe, error = get_recipe_service(recipe_id)
    if error:
        message, status = error
        return jsonify({"error": message}), status
    return jsonify(recipe), 200


@recipes_bp.route("/recipes/<int:recipe_id>", methods=["PATCH"])
@token_required
def update_recipe(recipe_id):
    data = request.get_json() or {}
    recipe, error = update_recipe_service(recipe_id, data, g.user_id, g.user_role)
    if error:
        message, status = error
        return jsonify({"error": message}), status
    return jsonify(recipe), 200


@recipes_bp.route("/recipes/<int:recipe_id>", methods=["DELETE"])
@token_required
def delete_recipe(recipe_id):
    result, error = delete_recipe_service(recipe_id, g.user_id, g.user_role)
    if error:
        message, status = error
        return jsonify({"error": message}), status
    return jsonify(result), 200