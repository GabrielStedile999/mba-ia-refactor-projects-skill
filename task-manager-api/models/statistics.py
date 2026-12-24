from sqlalchemy import case, func, select

from database import db
from models import Category, Task, User
from models.task import CLOSED


def overdue_condition(now):
    return (Task.due_date < now) & Task.status.not_in(CLOSED)


def totals(now, user_id=None):
    statement = select(
        Task.status,
        func.count(Task.id),
        func.count(case((overdue_condition(now), 1))),
        func.count(case((Task.priority <= 2, 1))),
    ).group_by(Task.status)
    if user_id is not None:
        statement = statement.where(Task.user_id == user_id)
    return db.session.execute(statement).all()


def by_priority():
    return dict(
        db.session.execute(
            select(Task.priority, func.count(Task.id)).group_by(Task.priority)
        ).all()
    )


def overdue_tasks(now):
    return db.session.scalars(
        select(Task).where(overdue_condition(now)).order_by(Task.id)
    ).all()


def recent(since):
    return db.session.execute(
        select(
            func.count(case((Task.created_at >= since, 1))),
            func.count(case(((Task.updated_at >= since) & (Task.status == "done"), 1))),
        )
    ).one()


def productivity():
    return db.session.execute(
        select(
            User.id,
            User.name,
            func.count(Task.id),
            func.count(case((Task.status == "done", 1))),
        )
        .outerjoin(User.tasks)
        .group_by(User.id, User.name)
        .order_by(User.id)
    ).all()


def category_count():
    return db.session.scalar(select(func.count(Category.id)))
