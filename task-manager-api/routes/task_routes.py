from controllers import tasks
from flask import Blueprint

task_bp = Blueprint("tasks", __name__)
task_bp.get("/tasks")(tasks.index)
task_bp.get("/tasks/<int:task_id>")(tasks.show)
task_bp.post("/tasks")(tasks.create)
task_bp.put("/tasks/<int:task_id>")(tasks.update)
task_bp.delete("/tasks/<int:task_id>")(tasks.delete)
task_bp.get("/tasks/search")(tasks.search)
task_bp.get("/tasks/stats")(tasks.stats)
