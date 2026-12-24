from flask import current_app, request
from models import User, repository
from services import auth, validation
from services.errors import DomainError
from utils.clock import utc_now

from controllers.http import body, current_user


def index():
    return [
        dict(user.to_dict(), task_count=count)
        for user, count in repository.with_counts(User)
    ]


def show(user_id):
    user = repository.require(User, user_id)
    return dict(user.to_dict(), tasks=[task.to_dict() for task in user.tasks])


def create():
    fields = validation.user_fields(body(), creating=True)
    privileged = fields.get("role", "user") != "user" or "active" in fields
    if privileged and (
        not request.headers.get("Authorization") or current_user().role != "admin"
    ):
        raise DomainError("Somente administradores podem definir privilégios", 403)
    user = auth.save_user(User(), fields)
    return user.to_dict(), 201


def authorize(user_id, admin_required=False):
    actor = current_user()
    if actor.role != "admin" and (actor.id != user_id or admin_required):
        raise DomainError("Acesso negado", 403)
    return repository.require(User, user_id)


def update(user_id):
    fields = validation.user_fields(body())
    user = authorize(user_id, "role" in fields or "active" in fields)
    return auth.save_user(user, fields).to_dict()


def delete(user_id):
    repository.delete(authorize(user_id))
    return {"message": "Usuário deletado com sucesso"}


def tasks(user_id):
    user = repository.require(User, user_id)
    now = utc_now()
    return [
        {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "priority": task.priority,
            "created_at": str(task.created_at),
            "due_date": str(task.due_date) if task.due_date else None,
            "overdue": task.is_overdue(now),
        }
        for task in user.tasks
    ]


def login():
    user = auth.authenticate(body())
    return {
        "message": "Login realizado com sucesso",
        "user": user.to_dict(),
        "token": auth.issue_token(user, current_app.config["SECRET_KEY"]),
    }
