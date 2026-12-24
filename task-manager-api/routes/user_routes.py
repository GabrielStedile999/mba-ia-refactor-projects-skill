from flask import Blueprint

from controllers import users

user_bp = Blueprint("users", __name__)
user_bp.get("/users")(users.index)
user_bp.get("/users/<int:user_id>")(users.show)
user_bp.post("/users")(users.create)
user_bp.put("/users/<int:user_id>")(users.update)
user_bp.delete("/users/<int:user_id>")(users.delete)
user_bp.get("/users/<int:user_id>/tasks")(users.tasks)
user_bp.post("/login")(users.login)
