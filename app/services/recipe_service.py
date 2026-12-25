from app.extensions import db
from app.models import (
    Recipe,
    User,
    create_recipe_in_db,
    delete_recipe_in_db,
    get_all_recipes,
    get_recipe_by_id,
    update_recipe_in_db,
)


def recipe_to_dict(row):
    if row is None:
        return None
    if isinstance(row, Recipe):
        return row.to_dict()
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "user_id": row["user_id"],
    }


def list_recipes_service():
    recipes = get_all_recipes()
    return [recipe.to_dict() for recipe in recipes], None


def list_recipes_by_owner_service(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return [], None
    recipes = sorted(user.recipes, key=lambda r: r.id)
    return [recipe.to_dict() for recipe in recipes], None


def get_recipe_service(recipe_id):
    recipe = get_recipe_by_id(recipe_id)
    if recipe is None:
        return None, ("Recipe not found", 404)
    return recipe.to_dict(), None


def create_recipe_service(data, user_id):
    title = (data.get("title") or "").strip()
    ingredients = data.get("ingredients")
    instructions = (data.get("instructions") or "").strip()

    if not title:
        return None, ("Title is required", 400)
    if not ingredients:
        return None, ("Ingredients are required", 400)

    if isinstance(ingredients, list):
        ingredients = ", ".join(str(item).strip() for item in ingredients if str(item).strip())
    else:
        ingredients = str(ingredients).strip()

    if not ingredients:
        return None, ("Ingredients are required", 400)

    recipe = create_recipe_in_db(title, ingredients, instructions, user_id)
    return recipe_to_dict(recipe), None


def update_recipe_service(recipe_id, data, user_id, role):
    existing = get_recipe_by_id(recipe_id)
    if existing is None:
        return None, ("Recipe not found", 404)

    if role != "admin" and existing.user_id != user_id:
        return None, ("Forbidden", 403)

    title = data.get("title", existing.title)
    ingredients = data.get("ingredients", existing.ingredients)
    instructions = data.get("instructions", existing.instructions)

    if isinstance(title, str):
        title = title.strip()
    if isinstance(instructions, str):
        instructions = instructions.strip()
    if isinstance(ingredients, list):
        ingredients = ", ".join(str(item).strip() for item in ingredients if str(item).strip())
    elif isinstance(ingredients, str):
        ingredients = ingredients.strip()

    if not title:
        return None, ("Title cannot be empty", 400)
    if not ingredients:
        return None, ("Ingredients cannot be empty", 400)

    recipe = update_recipe_in_db(recipe_id, title, ingredients, instructions)
    return recipe_to_dict(recipe), None


def delete_recipe_service(recipe_id, user_id, role):
    existing = get_recipe_by_id(recipe_id)
    if existing is None:
        return None, ("Recipe not found", 404)

    if role != "admin" and existing.user_id != user_id:
        return None, ("Forbidden", 403)

    delete_recipe_in_db(recipe_id)
    return {"message": "Recipe deleted"}, None