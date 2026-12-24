from flask import Blueprint

from controllers import categories

category_bp = Blueprint("categories", __name__)
category_bp.get("/categories")(categories.index)
category_bp.post("/categories")(categories.create)
category_bp.put("/categories/<int:cat_id>")(categories.update)
category_bp.delete("/categories/<int:cat_id>")(categories.delete)
