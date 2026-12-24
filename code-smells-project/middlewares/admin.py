from functools import wraps
from secrets import compare_digest

from flask import current_app, request

from services.errors import DomainError


def admin_only(handler):
    @wraps(handler)
    def check(*args, **kwargs):
        expected = current_app.config["ADMIN_TOKEN"]
        received = request.headers.get("X-Admin-Token", "")
        if not expected or not compare_digest(expected.encode(), received.encode()):
            raise DomainError("Acesso negado", 403)
        return handler(*args, **kwargs)

    return check
