from app.db import get_db
from app.extensions import db

recipe_tags = db.Table(
    "recipe_tags",
    db.Column(
        "recipe_id",
        db.Integer,
        db.ForeignKey("recipes.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column(
        "tag_id",
        db.Integer,
        db.ForeignKey("tags.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, nullable=False, unique=True)
    email = db.Column(db.String, nullable=False, unique=True)
    password_hash = db.Column(db.String, nullable=False)
    role = db.Column(db.String, nullable=False, default="user")

    recipes = db.relationship("Recipe", back_populates="owner")


class Tag(db.Model):
    __tablename__ = "tags"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)

    recipes = db.relationship(
        "Recipe",
        secondary=recipe_tags,
        back_populates="tags",
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
        }


class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False, unique=True)
    ingredients = db.Column(db.String, nullable=False)
    instructions = db.Column(db.String, nullable=False, default="")
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    prep_time_minutes = db.Column(db.Integer, nullable=True)

    owner = db.relationship("User", back_populates="recipes")
    tags = db.relationship(
        "Tag",
        secondary=recipe_tags,
        back_populates="recipes",
    )

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "ingredients": self.ingredients,
            "instructions": self.instructions,
            "user_id": self.user_id,
            "tags": [tag.name for tag in self.tags],
        }


def get_all_recipes():
    return Recipe.query.order_by(Recipe.id).all()


def get_recipe_by_id(recipe_id):
    return Recipe.query.filter_by(id=recipe_id).first()


def create_recipe_in_db(title, ingredients, instructions, user_id):
    recipe = Recipe(
        title=title,
        ingredients=ingredients,
        instructions=instructions,
        user_id=user_id,
    )
    db.session.add(recipe)
    db.session.commit()
    return recipe


def update_recipe_in_db(recipe_id, title, ingredients, instructions):
    recipe = get_recipe_by_id(recipe_id)
    if recipe is None:
        return None
    recipe.title = title
    recipe.ingredients = ingredients
    recipe.instructions = instructions
    db.session.commit()
    return recipe


def delete_recipe_in_db(recipe_id):
    db = get_db()
    db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()