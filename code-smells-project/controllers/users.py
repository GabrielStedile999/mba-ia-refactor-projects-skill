from werkzeug.security import check_password_hash, generate_password_hash

from controllers.http import body, success
from models import users
from services.errors import DomainError
from services.validation import credentials, text


def index():
    return success(users.all_users())


def show(user_id):
    return success(users.find(user_id))


def create():
    data = body()
    email, password = credentials(data)
    name = text(data.get("nome"), "Nome")
    user_id = users.create(name, email, generate_password_hash(password))
    return success({"id": user_id}, mensagem="Usuário criado"), 201


def login():
    email, password = credentials(body())
    user = users.by_email(email)
    if user is None or not check_password_hash(user["senha"], password):
        raise DomainError("Email ou senha inválidos", 401)
    return success(
        {k: user[k] for k in ("id", "nome", "email", "tipo")}, mensagem="Login OK"
    )
