from flask import request

from services.errors import DomainError


def body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        raise DomainError("Dados inválidos")
    return data


def success(data, **fields):
    return dict(dados=data, sucesso=True, **fields)
