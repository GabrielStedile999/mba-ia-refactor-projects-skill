from collections import Counter

from models import orders

from services.errors import DomainError
from services.validation import integer

DISCOUNT_TIERS = ((10_000, 0.10), (5_000, 0.05), (1_000, 0.02))
STATUSES = ("pendente", "aprovado", "enviado", "entregue", "cancelado")
MAX_ITEMS = 500


def place(data):
    user_id = integer(data.get("usuario_id"), "Usuário")
    items = data.get("itens")
    if not isinstance(items, list) or not 1 <= len(items) <= MAX_ITEMS:
        raise DomainError("Itens inválidos")
    quantities = Counter()
    for item in items:
        if not isinstance(item, dict):
            raise DomainError("Item inválido")
        key = integer(item.get("produto_id"), "Produto")
        qty = integer(item.get("quantidade"), "Quantidade")
        quantities[key] = integer(quantities[key] + qty, "Quantidade")
    return orders.save(user_id, quantities)


def change_status(order_id, status):
    if status not in STATUSES:
        raise DomainError("Status inválido")
    orders.change_status(order_id, status)


def report():
    stats = orders.sales()
    gross = stats["faturamento_bruto"]
    total = stats["total_pedidos"]
    rate = next((rate for threshold, rate in DISCOUNT_TIERS if gross > threshold), 0)
    stats.update(
        faturamento_bruto=round(gross, 2),
        desconto_aplicavel=round(gross * rate, 2),
        faturamento_liquido=round(gross * (1 - rate), 2),
        ticket_medio=round(gross / total, 2) if total else 0,
    )
    return stats
