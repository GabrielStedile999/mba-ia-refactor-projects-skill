from flask import current_app, request

from services import auth
from services.errors import DomainError


def body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        raise DomainError("Dados inválidos")
    return data


def current_user():
    token = request.headers.get("Authorization", "")
    if not token.startswith("Bearer "):
        raise DomainError("Login obrigatório", 401)
    settings = current_app.config
    return auth.actor(token[7:], settings["SECRET_KEY"], settings["TOKEN_TTL"])
