from app.db import get_db
from app.extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, nullable=False, unique=True)
    email = db.Column(db.String, nullable=False, unique=True)
    password_hash = db.Column(db.String, nullable=False)
    role = db.Column(db.String, nullable=False, default="user")

class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False, unique=True)
    ingredients = db.Column(db.String, nullable=False)
    instructions = db.Column(db.String, nullable=False, default="")
    is_public = db.Column(db.Integer, nullable=False, default=1)
    owner_id = db.Column(db.Integer, nullable=False)


def get_all_recipes():
    db = get_db()
    return db.execute(
        "SELECT id, title, ingredients, instructions, owner_id FROM recipes"
    ).fetchall()


def get_recipe_by_id(recipe_id):
    db = get_db()
    return db.execute(
        "SELECT id, title, ingredients, instructions, owner_id FROM recipes WHERE id = ?",
        (recipe_id,),
    ).fetchone()


def get_recipes_by_owner(owner_id):
    db = get_db()
    return db.execute(
        "SELECT id, title, ingredients, instructions, owner_id FROM recipes WHERE owner_id = ?",
        (owner_id,),
    ).fetchall()


def create_recipe_in_db(title, ingredients, instructions, owner_id):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO recipes (title, ingredients, instructions, owner_id) VALUES (?, ?, ?, ?)",
        (title, ingredients, instructions, owner_id),
    )
    db.commit()
    return get_recipe_by_id(cursor.lastrowid)


def update_recipe_in_db(recipe_id, title, ingredients, instructions):
    db = get_db()
    db.execute(
        "UPDATE recipes SET title = ?, ingredients = ?, instructions = ? WHERE id = ?",
        (title, ingredients, instructions, recipe_id),
    )
    db.commit()
    return get_recipe_by_id(recipe_id)


def delete_recipe_in_db(recipe_id):
    db = get_db()
    db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()