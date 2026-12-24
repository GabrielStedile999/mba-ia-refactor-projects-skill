from models.orders import list_orders
from services import orders

from controllers.http import body, success


def index(user_id=None):
    return success(list_orders(user_id))


def create():
    return success(orders.place(body()), mensagem="Pedido criado com sucesso"), 201


def update(order_id):
    orders.change_status(order_id, body().get("status"))
    return {"sucesso": True, "mensagem": "Status atualizado"}


def report():
    return success(orders.report())
