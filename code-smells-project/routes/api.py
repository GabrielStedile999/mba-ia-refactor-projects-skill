from flask import Blueprint

from controllers import orders, products, system, users
from middlewares.admin import admin_only

api = Blueprint("api", __name__)
api.get("/")(system.index)
api.get("/health")(system.health)
api.get("/produtos", endpoint="products")(products.index)
api.get("/produtos/busca")(products.search)
api.get("/produtos/<int:product_id>", endpoint="product")(products.show)
api.post("/produtos", endpoint="create_product")(products.create)
api.put("/produtos/<int:product_id>", endpoint="update_product")(products.update)
api.delete("/produtos/<int:product_id>")(products.delete)
api.get("/usuarios", endpoint="users")(users.index)
api.get("/usuarios/<int:user_id>", endpoint="user")(users.show)
api.post("/usuarios", endpoint="create_user")(users.create)
api.post("/login")(users.login)
api.post("/pedidos", endpoint="create_order")(orders.create)
api.get("/pedidos", endpoint="orders")(orders.index)
api.get("/pedidos/usuario/<int:user_id>", endpoint="user_orders")(orders.index)
api.put("/pedidos/<int:order_id>/status", endpoint="update_order")(orders.update)
api.get("/relatorios/vendas")(orders.report)
api.post("/admin/query")(admin_only(system.query))
api.post("/admin/reset-db")(admin_only(system.reset))
