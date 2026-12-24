from flask import current_app

from controllers.http import body, success
from models import system
from services.errors import DomainError

VERSION = "1.0.0"


def index():
    return dict(
        mensagem="Bem-vindo à API da Loja",
        versao=VERSION,
        endpoints=dict(
            produtos="/produtos",
            usuarios="/usuarios",
            pedidos="/pedidos",
            login="/login",
            relatorios="/relatorios/vendas",
            health="/health",
        ),
    )


def health():
    return dict(
        status="ok", database="connected", counts=system.counts(), versao=VERSION
    )


def query():
    return success(system.diagnostic(body().get("sql")))


def reset():
    if not current_app.config["ALLOW_DB_RESET"]:
        raise DomainError("Reset desabilitado", 403)
    system.reset()
    return dict(sucesso=True, mensagem="Banco de dados resetado")
