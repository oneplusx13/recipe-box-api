from flask import Blueprint, g, jsonify, request

from .models import (
    create_recipe_in_db,
    delete_recipe_in_db,
    get_recipe_by_id,
)
from .services.auth_service import token_required
from .services.recipe_service import (
    list_recipes_by_owner_service,
    recipe_to_dict,
    update_recipe_service,
)

recipes_bp = Blueprint("recipes", __name__, url_prefix="")


@recipes_bp.get("/recipes")
@token_required
def list_recipes():
    recipes, error = list_recipes_by_owner_service(g.user_id)
    if error:
        message, status = error
        return jsonify({"error": message}), status
    return jsonify(recipes), 200


@recipes_bp.get("/recipes/owner/<int:owner_id>")
def list_recipes_by_owner(owner_id):
    recipes, error = list_recipes_by_owner_service(owner_id)
    if error:
        message, status = error
        return jsonify({"error": message}), status
    return jsonify(recipes), 200


@recipes_bp.get("/recipes/<int:recipe_id>")
def get_recipe(recipe_id):
    row = get_recipe_by_id(recipe_id)
    if row is None:
        return jsonify({"error": "Recipe not found"}), 404
    return jsonify(recipe_to_dict(row)), 200


@recipes_bp.post("/recipes")
@token_required
def create_recipe():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    ingredients = data.get("ingredients")
    instructions = (data.get("instructions") or "").strip()

    if not title or not instructions:
        return jsonify({"error": "title and instructions are required"}), 400

    if isinstance(ingredients, list):
        ingredients_str = ", ".join(str(i).strip() for i in ingredients if str(i).strip())
    elif isinstance(ingredients, str):
        ingredients_str = ingredients.strip()
    else:
        return jsonify({"error": "ingredients must be a list or string"}), 400

    row = create_recipe_in_db(title, ingredients_str, instructions, g.user_id)
    return jsonify(recipe_to_dict(row)), 201


@recipes_bp.patch("/recipes/<int:recipe_id>")
@token_required
def update_recipe(recipe_id):
    data = request.get_json(silent=True) or {}
    updated, error = update_recipe_service(recipe_id, data, g.user_id, g.user_role)
    if error:
        message, status = error
        return jsonify({"error": message}), status
    return jsonify(recipe_to_dict(updated)), 200


@recipes_bp.delete("/recipes/<int:recipe_id>")
@token_required
def delete_recipe(recipe_id):
    row = get_recipe_by_id(recipe_id)
    if row is None:
        return jsonify({"error": "Recipe not found"}), 404

    if g.user_role != "admin" and row["owner_id"] != g.user_id:
        return jsonify({"error": "Forbidden"}), 403

    delete_recipe_in_db(recipe_id)
    return jsonify({"message": f"Recipe {recipe_id} deleted"}), 200