from flask import request

from controllers.http import body
from models import Task, repository
from services import reports, validation
from utils.clock import utc_now


def index():
    now = utc_now()
    return [
        dict(
            task.to_dict(),
            overdue=task.is_overdue(now),
            user_name=task.user.name if task.user else None,
            category_name=task.category.name if task.category else None,
        )
        for task in repository.task_list(with_names=True)
    ]


def show(task_id):
    task = repository.require(Task, task_id)
    return dict(task.to_dict(), overdue=task.is_overdue(utc_now()))


def create():
    fields = validation.task_fields(body(), creating=True)
    return repository.save(Task(), fields).to_dict(), 201


def update(task_id):
    task = repository.require(Task, task_id)
    fields = validation.task_fields(body())
    return repository.save(task, dict(fields, updated_at=utc_now())).to_dict()


def delete(task_id):
    repository.delete(repository.require(Task, task_id))
    return {"message": "Task deletada com sucesso"}


def search():
    args = request.args
    items = repository.task_list(term=args.get("q"), **validation.task_filters(args))
    return [item.to_dict() for item in items]


def stats():
    return reports.task_stats()
