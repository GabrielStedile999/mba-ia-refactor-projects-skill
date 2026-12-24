from database import get_db
from services.errors import DomainError


def save(user_id, quantities):
    with get_db() as db:
        db.execute("BEGIN IMMEDIATE")
        if not db.execute("SELECT 1 FROM usuarios WHERE id=?", (user_id,)).fetchone():
            raise DomainError("Usuário não encontrado")
        markers = ",".join("?" for _ in quantities)
        products = db.execute(
            f"SELECT id,preco FROM produtos WHERE id IN ({markers})", tuple(quantities)
        ).fetchall()
        if len(products) != len(quantities):
            raise DomainError("Produto não encontrado")
        items = [(p["id"], quantities[p["id"]], p["preco"]) for p in products]
        total = round(sum(qty * price for _, qty, price in items), 2)
        order_id = db.execute(
            "INSERT INTO pedidos(usuario_id,total) VALUES (?,?)", (user_id, total)
        ).lastrowid
        for product_id, qty, _ in items:
            updated = db.execute(
                "UPDATE produtos SET estoque=estoque-? WHERE id=? AND estoque>=?",
                (qty, product_id, qty),
            )
            if not updated.rowcount:
                raise DomainError("Estoque insuficiente")
        db.executemany(
            "INSERT INTO itens_pedido(pedido_id,produto_id,quantidade,preco_unitario) VALUES(?,?,?,?)",
            [(order_id, *item) for item in items],
        )
        return {"pedido_id": order_id, "total": total}


def list_orders(user_id=None):
    rows = get_db().execute(
        """
        SELECT p.id,p.usuario_id,p.status,p.total,p.criado_em,i.produto_id,i.quantidade,
               i.preco_unitario,coalesce(pr.nome,'Desconhecido') AS produto_nome
        FROM pedidos p LEFT JOIN itens_pedido i ON i.pedido_id=p.id
        LEFT JOIN produtos pr ON pr.id=i.produto_id
        WHERE (? IS NULL OR p.usuario_id=?) ORDER BY p.id,i.id""",
        (user_id, user_id),
    )
    orders = {}
    for row in rows:
        key = row["id"]
        if key not in orders:
            orders[key] = {
                k: row[k] for k in ("id", "usuario_id", "status", "total", "criado_em")
            }
            orders[key]["itens"] = []
        if row["produto_id"] is not None:
            orders[key]["itens"].append(
                {
                    k: row[k]
                    for k in (
                        "produto_id",
                        "produto_nome",
                        "quantidade",
                        "preco_unitario",
                    )
                }
            )
    return list(orders.values())


def change_status(order_id, status):
    with get_db() as db:
        if not db.execute(
            "UPDATE pedidos SET status=? WHERE id=?", (status, order_id)
        ).rowcount:
            raise DomainError("Pedido não encontrado", 404)


def sales():
    return dict(
        get_db()
        .execute("""
        SELECT count(*) total_pedidos, coalesce(sum(total),0) faturamento_bruto,
               count(*) FILTER(WHERE status='pendente') pedidos_pendentes,
               count(*) FILTER(WHERE status='aprovado') pedidos_aprovados,
               count(*) FILTER(WHERE status='cancelado') pedidos_cancelados
        FROM pedidos""")
        .fetchone()
    )
