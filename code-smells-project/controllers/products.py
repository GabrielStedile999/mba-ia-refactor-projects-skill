from flask import request
from models import products
from services.validation import filter_price, product

from controllers.http import body, success


def index():
    return success(products.search())


def search():
    args = request.args
    results = products.search(
        args.get("q", ""),
        args.get("categoria") or None,
        filter_price(args.get("preco_min")),
        filter_price(args.get("preco_max")),
    )
    return success(results, total=len(results))


def show(product_id):
    return success(products.find(product_id))


def create():
    product_id = products.create(product(body()))
    return success({"id": product_id}, mensagem="Produto criado"), 201


def update(product_id):
    products.update(product_id, product(body()))
    return {"sucesso": True, "mensagem": "Produto atualizado"}


def delete(product_id):
    products.delete(product_id)
    return {"sucesso": True, "mensagem": "Produto deletado"}
