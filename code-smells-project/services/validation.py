import re
from math import isfinite

from services.errors import DomainError

CATEGORIES = ("informatica", "moveis", "vestuario", "geral", "eletronicos", "livros")
MAX_INT = 2**63 - 1


def text(value, name, minimum=1, maximum=200):
    if not isinstance(value, str) or not minimum <= len(value.strip()) <= maximum:
        raise DomainError(f"{name} inválido")
    return value.strip()


def integer(value, name, minimum=1):
    if type(value) is not int or not minimum <= value <= MAX_INT:
        raise DomainError(f"{name} inválido")
    return value


def price(value):
    if (
        type(value) not in (int, float)
        or not 0 <= value <= MAX_INT
        or not isfinite(value)
    ):
        raise DomainError("Preço inválido")
    return value


def product(data):
    category = data.get("categoria", "geral")
    if category not in CATEGORIES:
        raise DomainError("Categoria inválida")
    return {
        "nome": text(data.get("nome"), "Nome", 2),
        "descricao": text(data.get("descricao", ""), "Descrição", 0, 4000),
        "preco": price(data.get("preco")),
        "estoque": integer(data.get("estoque"), "Estoque", 0),
        "categoria": category,
    }


def credentials(data):
    email = text(data.get("email"), "Email", maximum=254).lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise DomainError("Email inválido")
    password = data.get("senha")
    if not isinstance(password, str) or not 1 <= len(password) <= 512:
        raise DomainError("Senha inválida")
    return email, password


def filter_price(value):
    if value is None or value == "":
        return None
    try:
        return price(float(value))
    except ValueError:
        raise DomainError("Preço inválido") from None
