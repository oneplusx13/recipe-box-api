import asyncio

import httpx
from flask import Blueprint, current_app, jsonify, request

from .auth import verify_user_jwt

gateway_bp = Blueprint("gateway", __name__)


async def _fetch_service(client, url, headers, timeout):
    """Call a downstream service and return (data, error)."""
    try:
        resp = await client.get(url, headers=headers, timeout=timeout)
        if resp.status_code == 200:
            return resp.json(), None
        return None, f"status_{resp.status_code}"
    except httpx.TimeoutException:
        return None, "timeout"
    except httpx.RequestError:
        return None, "unavailable"


@gateway_bp.route("/me", methods=["GET"])
async def me():
    # 1. Validate the user JWT at the edge
    payload = verify_user_jwt(request)
    if payload is None:
        return jsonify({"error": "invalid or missing user token"}), 401

    auth_header = request.headers.get("Authorization", "")
    internal_token = current_app.config["INTERNAL_SERVICE_TOKEN"]
    timeout = current_app.config["REQUEST_TIMEOUT"]

    downstream_headers = {
        "Authorization": auth_header,
        "X-Internal-Token": internal_token,
    }

    users_url = f"{current_app.config['USERS_SERVICE_URL']}/me"
    recipes_url = f"{current_app.config['RECIPES_SERVICE_URL']}/recipes"

    # 2. Fan out concurrently with per-call timeouts
    async with httpx.AsyncClient() as client:
        user_outcome, recipes_outcome = await asyncio.gather(
            _fetch_service(client, users_url, downstream_headers, timeout),
            _fetch_service(client, recipes_url, downstream_headers, timeout),
            return_exceptions=True,
        )

    # 3. Unpack results and build errors map
    errors = {}

    if isinstance(user_outcome, Exception):
        user_data = None
        errors["user"] = "unavailable"
    else:
        user_data, user_err = user_outcome
        if user_err:
            errors["user"] = user_err

    if isinstance(recipes_outcome, Exception):
        recipes_data = None
        errors["recipes"] = "unavailable"
    else:
        raw_recipes, recipes_err = recipes_outcome
        if recipes_err:
            recipes_data = None
            errors["recipes"] = recipes_err
        else:
            recipes_data = raw_recipes.get("recipes", [])

    # 4. Fan in and return complete or partial response
    return (
        jsonify(
            {
                "partial": bool(errors),
                "user": user_data,
                "recipes": recipes_data,
                "errors": errors,
            }
        ),
        200,
    )