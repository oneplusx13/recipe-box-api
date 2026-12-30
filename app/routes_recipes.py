import asyncio
import time

import httpx
from flask import Blueprint, current_app, g, jsonify, request

from app.extensions import cache
from app.services.auth_service import token_required
from app.services.recipe_service import (
    create_recipe_service,
    delete_recipe_service,
    get_recipe_service,
    list_recipes_service,
    update_recipe_service,
    update_recipe_tags,
)

recipes_bp = Blueprint("recipes", __name__)


@recipes_bp.route("/recipes", methods=["GET"])
@cache.cached(timeout=30, key_prefix="recipes_list")
def list_recipes():
    recipes, error = list_recipes_service()
    if error:
        message, status = error
        return jsonify({"error": message}), status
    return jsonify(recipes), 200


@recipes_bp.route("/recipes/<int:recipe_id>", methods=["GET"])
def get_recipe(recipe_id):
    recipe, error = get_recipe_service(recipe_id)
    if error:
        message, status = error
        return jsonify({"error": message}), status
    return jsonify(recipe), 200


@recipes_bp.route("/recipes", methods=["POST"])
@token_required
def create_recipe():
    data = request.get_json() or {}
    recipe, error = create_recipe_service(data, g.user_id)
    if error:
        message, status = error
        return jsonify({"error": message}), status
    cache.delete("recipes_list")
    return jsonify(recipe), 201


@recipes_bp.route("/recipes/<int:recipe_id>", methods=["PATCH"])
@token_required
def update_recipe(recipe_id):
    data = request.get_json() or {}
    recipe, error = update_recipe_service(recipe_id, data, g.user_id, g.user_role)
    if error:
        message, status = error
        return jsonify({"error": message}), status
    cache.delete("recipes_list")
    return jsonify(recipe), 200


@recipes_bp.route("/recipes/<int:recipe_id>", methods=["DELETE"])
@token_required
def delete_recipe(recipe_id):
    result, error = delete_recipe_service(recipe_id, g.user_id, g.user_role)
    if error:
        message, status = error
        return jsonify({"error": message}), status
    cache.delete("recipes_list")
    return jsonify(result), 200


@recipes_bp.route("/recipes/<int:recipe_id>/tags", methods=["POST"])
@token_required
def set_recipe_tags(recipe_id):
    data = request.get_json() or {}
    tag_names = data.get("tags")

    if not isinstance(tag_names, list):
        return jsonify({"error": "'tags' must be a list of strings"}), 400

    recipe, error = update_recipe_tags(recipe_id, g.user_id, tag_names)
    if error:
        message, status = error
        return jsonify({"error": message}), status

    cache.delete("recipes_list")
    return jsonify(recipe), 200


@recipes_bp.route("/async-test", methods=["GET"])
async def async_test():
    start = time.perf_counter()

    async def fake_work(label):
        await asyncio.sleep(1)
        return {"task": label, "status": "done"}

    calls = [
        fake_work("call_1"),
        fake_work("call_2"),
        fake_work("call_3"),
    ]
    results = await asyncio.gather(*calls)

    elapsed = round(time.perf_counter() - start, 4)
    return jsonify({
        "status": "ok",
        "elapsed_seconds": elapsed,
        "count": len(results),
        "results": results,
    }), 200


@recipes_bp.route("/multi-recipes", methods=["GET"])
async def multi_recipes():
    mode = request.args.get("mode", "sequential").lower()
    base_url = current_app.config.get("SLOW_SERVICE_URL")
    start = time.perf_counter()

    if mode == "concurrent":
        async def fetch_one(client, label):
            try:
                response = await client.get("/delay/1")
                return {
                    "task": label,
                    "status": "done",
                    "status_code": response.status_code,
                }
            except (httpx.TimeoutException, asyncio.TimeoutError):
                return {
                    "task": label,
                    "status": "timeout",
                    "error": "Request timed out",
                }
            except httpx.RequestError as exc:
                return {
                    "task": label,
                    "status": "error",
                    "error": str(exc),
                }

        async with httpx.AsyncClient(base_url=base_url, timeout=10.0) as client:
            results = await asyncio.gather(
                fetch_one(client, "call_1"),
                fetch_one(client, "call_2"),
                fetch_one(client, "call_3"),
            )
    else:
        mode = "sequential"

        def sync_slow_call(label):
            time.sleep(1)
            return {"task": label, "status": "done"}

        results = [
            sync_slow_call("call_1"),
            sync_slow_call("call_2"),
            sync_slow_call("call_3"),
        ]

    elapsed = round(time.perf_counter() - start, 4)
    return jsonify({
        "mode": mode,
        "elapsed_seconds": elapsed,
        "count": len(results),
        "results": results,
    }), 200