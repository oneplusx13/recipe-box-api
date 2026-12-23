from app.models import get_recipe_by_id, get_recipes_by_owner, update_recipe_in_db


def recipe_to_dict(row):
    ingredients_raw = row["ingredients"] or ""
    ingredients = [item.strip() for item in ingredients_raw.split(",") if item.strip()]
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": ingredients,
        "instructions": row["instructions"],
        "owner_id": row["owner_id"],
    }


def list_recipes_by_owner_service(owner_id):
    if owner_id <= 0:
        return None, ("owner_id must be a positive integer", 400)

    rows = get_recipes_by_owner(owner_id)
    return [recipe_to_dict(row) for row in rows], None


def update_recipe_service(recipe_id, data, user_id, user_role):
    row = get_recipe_by_id(recipe_id)
    if row is None:
        return None, ("Recipe not found", 404)

    if user_role != "admin" and row["owner_id"] != user_id:
        return None, ("Forbidden", 403)

    title = data.get("title", row["title"])
    instructions = data.get("instructions", row["instructions"])
    ingredients = data.get("ingredients", row["ingredients"])

    if isinstance(ingredients, list):
        ingredients_str = ", ".join(str(i).strip() for i in ingredients if str(i).strip())
    else:
        ingredients_str = str(ingredients)

    updated = update_recipe_in_db(recipe_id, title, ingredients_str, instructions)
    return updated, None