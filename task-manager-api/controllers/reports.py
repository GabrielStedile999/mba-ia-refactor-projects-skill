from models import User, repository
from services import reports


def summary():
    return reports.summary()


def by_user(user_id):
    user = repository.require(User, user_id)
    return {
        "user": {"id": user.id, "name": user.name, "email": user.email},
        "statistics": reports.task_stats(user_id),
    }
