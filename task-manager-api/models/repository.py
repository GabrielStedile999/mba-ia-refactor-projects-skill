from sqlalchemy import func, or_, select
from sqlalchemy.orm import joinedload

from database import db
from models import Category, Task, User
from services.errors import DomainError

MISSING = {
    User: "Usuário não encontrado",
    Task: "Task não encontrada",
    Category: "Categoria não encontrada",
}


def require(model, key):
    entity = db.session.get(model, key)
    if entity is None:
        raise DomainError(
            MISSING[model],
            404,
        )
    return entity


def user_for_email(email):
    return db.session.scalar(select(User).filter_by(email=email))


def save(entity, fields):
    for key, value in fields.items():
        setattr(entity, key, value)
    db.session.add(entity)
    db.session.commit()
    return entity


def delete(entity):
    db.session.delete(entity)
    db.session.commit()


def task_list(term=None, with_names=False, **filters):
    statement = select(Task).filter_by(**filters).order_by(Task.id)
    if with_names:
        statement = statement.options(joinedload(Task.user), joinedload(Task.category))
    if term:
        pattern = f"%{term}%"
        statement = statement.where(
            or_(Task.title.like(pattern), Task.description.like(pattern))
        )
    return db.session.scalars(statement).all()


def with_counts(model):
    query = (
        select(model, func.count(Task.id))
        .outerjoin(model.tasks)
        .group_by(model.id)
        .order_by(model.id)
    )
    return db.session.execute(query).all()
