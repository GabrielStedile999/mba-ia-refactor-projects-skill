import re
from datetime import datetime

from models import Category, User, repository
from models.task import PRIORITIES, STATUSES
from models.user import ROLES

from services.errors import DomainError


def text(value, label, limit, minimum=1):
    if not isinstance(value, str) or not minimum <= len(value.strip()) <= limit:
        raise DomainError(f"{label} inválido")
    return value.strip()


def email_address(value):
    email = text(value, "Email", 150)
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise DomainError("Email inválido")
    return email


def positive(value, limit=2**63 - 1):
    if type(value) is not int or not 1 <= value <= limit:
        raise DomainError(f"Inteiro esperado entre 1 e {limit}")
    return value


def status(value):
    if value not in STATUSES:
        raise DomainError("Status inválido")
    return value


def task_filters(args):
    fields = {}
    for key, limit in (("priority", len(PRIORITIES)), ("user_id", 2**63 - 1)):
        value = args.get(key)
        if value:
            if len(value) > 19 or not value.isdecimal():
                raise DomainError("Filtro inválido")
            fields[key] = positive(int(value), limit)
    if args.get("status"):
        fields["status"] = status(args["status"])
    return fields


def description(data, fields, limit):
    if "description" in data:
        value = data["description"]
        fields["description"] = (
            None if value is None else text(value, "Descrição", limit, 0)
        )


def task_fields(data, creating=False):
    fields = {"description": ""} if creating else {}
    if creating or "title" in data:
        fields["title"] = text(data.get("title"), "Título", 200, 3)
    description(data, fields, 100_000)
    if "priority" in data:
        fields["priority"] = positive(data["priority"], len(PRIORITIES))
    if "status" in data:
        fields["status"] = status(data["status"])
    for field, model in (("user_id", User), ("category_id", Category)):
        if field in data:
            key = data[field]
            if key is not None:
                repository.require(model, positive(key))
            fields[field] = key
    if "due_date" in data:
        value = data["due_date"]
        try:
            fields["due_date"] = (
                None if value in (None, "") else datetime.strptime(value, "%Y-%m-%d")
            )
        except (ValueError, TypeError):
            raise DomainError("Formato de data inválido. Use YYYY-MM-DD") from None
    if "tags" in data:
        value = data["tags"]
        if isinstance(value, list):
            value = ",".join(text(item, "Tag", 500) for item in value)
        fields["tags"] = None if value is None else text(value, "Tags", 500, 0)
    if not fields:
        raise DomainError("Nenhum campo válido")
    return fields


def category_fields(data, creating=False):
    fields = {"description": ""} if creating else {}
    if creating or "name" in data:
        fields["name"] = text(data.get("name"), "Nome", 100)
    description(data, fields, 300)
    if "color" in data:
        color = text(data["color"], "Cor", 7)
        if not re.fullmatch("#[0-9a-fA-F]{6}", color):
            raise DomainError("Cor inválida")
        fields["color"] = color
    if not fields:
        raise DomainError("Nenhum campo válido")
    return fields


def user_fields(data, creating=False):
    fields = {}
    if creating or "name" in data:
        fields["name"] = text(data.get("name"), "Nome", 100)
    if creating or "email" in data:
        fields["email"] = email_address(data.get("email"))
    if creating or "password" in data:
        value = data.get("password")
        if not isinstance(value, str) or not 4 <= len(value) <= 512:
            raise DomainError("Senha deve ter entre 4 e 512 caracteres")
        fields["password"] = value
    if "role" in data:
        if data["role"] not in ROLES:
            raise DomainError("Role inválido")
        fields["role"] = data["role"]
    if "active" in data:
        if type(data["active"]) is not bool:
            raise DomainError("Valor de active inválido")
        fields["active"] = data["active"]
    if not fields:
        raise DomainError("Nenhum campo válido")
    return fields
