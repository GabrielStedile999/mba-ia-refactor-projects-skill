from flask import current_app
from models import system
from services.errors import DomainError

from controllers.http import body, success

VERSION = "1.0.0"


def index():
    return {
        "mensagem": "Bem-vindo à API da Loja",
        "versao": VERSION,
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health",
        },
    }


def health():
    return {
        "status": "ok",
        "database": "connected",
        "counts": system.counts(),
        "versao": VERSION,
    }


def query():
    return success(system.diagnostic(body().get("sql")))


def reset():
    if not current_app.config["ALLOW_DB_RESET"]:
        raise DomainError("Reset desabilitado", 403)
    system.reset()
    return {"sucesso": True, "mensagem": "Banco de dados resetado"}
