from database import get_db
from services.errors import DomainError


def search(term="", category=None, minimum=None, maximum=None):
    conditions, args = [], []
    if term:
        conditions.append("(nome LIKE ? OR descricao LIKE ?)")
        args.extend([f"%{term}%"] * 2)
    for clause, value in (
        ("categoria = ?", category),
        ("preco >= ?", minimum),
        ("preco <= ?", maximum),
    ):
        if value is not None:
            conditions.append(clause)
            args.append(value)
    where = " WHERE " + " AND ".join(conditions) if conditions else ""
    return [
        dict(row)
        for row in get_db().execute(
            "SELECT * FROM produtos" + where + " ORDER BY id", args
        )
    ]


def find(product_id):
    row = (
        get_db().execute("SELECT * FROM produtos WHERE id=?", (product_id,)).fetchone()
    )
    if not row:
        raise DomainError("Produto não encontrado", 404)
    return dict(row)


def create(data):
    with get_db() as db:
        return db.execute(
            """INSERT INTO produtos (nome,descricao,preco,estoque,categoria)
                              VALUES (:nome,:descricao,:preco,:estoque,:categoria)""",
            data,
        ).lastrowid


def update(product_id, data):
    with get_db() as db:
        changed = db.execute(
            """UPDATE produtos SET nome=:nome,descricao=:descricao,preco=:preco,
                        estoque=:estoque,categoria=:categoria WHERE id=:id""",
            dict(data, id=product_id),
        )
        if not changed.rowcount:
            raise DomainError("Produto não encontrado", 404)


def delete(product_id):
    with get_db() as db:
        if not db.execute("DELETE FROM produtos WHERE id=?", (product_id,)).rowcount:
            raise DomainError("Produto não encontrado", 404)
