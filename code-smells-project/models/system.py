from database import get_db
from services.errors import DomainError


def counts():
    return dict(
        get_db()
        .execute("""SELECT (SELECT COUNT(*) FROM produtos) produtos,
        (SELECT COUNT(*) FROM usuarios) usuarios, (SELECT COUNT(*) FROM pedidos) pedidos""")
        .fetchone()
    )


def reset():
    with get_db() as db:
        for command in (
            "DELETE FROM itens_pedido",
            "DELETE FROM pedidos",
            "DELETE FROM produtos",
            "DELETE FROM usuarios",
        ):
            db.execute(command)


def diagnostic(key):
    if not isinstance(key, str) or key.strip().upper() != "SELECT 1":
        raise DomainError("Somente o diagnóstico SELECT 1 é permitido")
    return [dict(get_db().execute("SELECT 1").fetchone())]
