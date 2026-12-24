from datetime import timedelta

from models import statistics
from models.task import PRIORITIES, STATUSES
from utils.clock import utc_now

REPORT_WINDOW = timedelta(days=7)


def percent(value, total):
    return round(100 * value / total, 2) if total else 0


def counts(now, user_id=None):
    rows = statistics.totals(now, user_id)
    statuses = dict.fromkeys(STATUSES, 0)
    overdue = high = 0
    for status, count, late, important in rows:
        statuses[status] = count
        overdue += late
        high += important
    return statuses, overdue, high


def task_stats(user_id=None):
    statuses, overdue, high = counts(utc_now(), user_id)
    total = sum(statuses.values())
    stats = dict(
        **statuses, overdue=overdue, completion_rate=percent(statuses["done"], total)
    )
    if user_id is None:
        return dict(stats, total=total)
    return dict(stats, total_tasks=total, high_priority=high)


def summary():
    now = utc_now()
    statuses, late, _ = counts(now)
    priorities = statistics.by_priority()
    created, done = statistics.recent(now - REPORT_WINDOW)
    users = [
        {
            "user_id": key,
            "user_name": name,
            "total_tasks": total,
            "completed_tasks": completed,
            "completion_rate": percent(completed, total),
        }
        for key, name, total, completed in statistics.productivity()
    ]
    overdue = [
        {
            "id": task.id,
            "title": task.title,
            "due_date": str(task.due_date),
            "days_overdue": (now - task.due_date).days,
        }
        for task in statistics.overdue_tasks(now)
    ]
    return {
        "generated_at": str(now),
        "overview": {
            "total_tasks": sum(statuses.values()),
            "total_users": len(users),
            "total_categories": statistics.category_count(),
        },
        "tasks_by_status": statuses,
        "tasks_by_priority": {
            name: priorities.get(i, 0) for i, name in enumerate(PRIORITIES, 1)
        },
        "overdue": {"count": late, "tasks": overdue},
        "recent_activity": {
            "tasks_created_last_7_days": created,
            "tasks_completed_last_7_days": done,
        },
        "user_productivity": users,
    }
