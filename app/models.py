from .db import get_db


def get_all_recipes():
    db = get_db()
    rows = db.execute(
        "SELECT id, title, ingredients, instructions, owner_id FROM recipes"
    ).fetchall()
    return rows


def get_recipe_by_id(recipe_id):
    db = get_db()
    row = db.execute(
        "SELECT id, title, ingredients, instructions, owner_id FROM recipes WHERE id = ?",
        (recipe_id,),
    ).fetchone()
    return row


def create_recipe_in_db(title, ingredients_str, instructions, owner_id):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO recipes (title, ingredients, instructions, owner_id) VALUES (?, ?, ?, ?)",
        (title, ingredients_str, instructions, owner_id),
    )
    db.commit()
    return get_recipe_by_id(cursor.lastrowid)


def update_recipe_in_db(recipe_id, title, ingredients_str, instructions):
    db = get_db()
    db.execute(
        "UPDATE recipes SET title = ?, ingredients = ?, instructions = ? WHERE id = ?",
        (title, ingredients_str, instructions, recipe_id),
    )
    db.commit()
    return get_recipe_by_id(recipe_id)


def delete_recipe_in_db(recipe_id):
    db = get_db()
    db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()