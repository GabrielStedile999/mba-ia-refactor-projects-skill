import hmac

from itsdangerous import BadData, URLSafeTimedSerializer

from models import User, repository
from services.errors import DomainError
from services.validation import email_address


def session_tag(user, key):
    # Invalida sessões após uma troca de senha ou reutilização do mesmo ID.
    return hmac.digest(key.encode(), user.password.encode(), "sha256").hex()


def issue_token(user, key):
    return URLSafeTimedSerializer(key, salt="task-manager.login").dumps(
        [user.id, session_tag(user, key)]
    )


def actor(token, key, ttl):
    try:
        user_id, tag = URLSafeTimedSerializer(key, salt="task-manager.login").loads(
            token, max_age=ttl
        )
    except BadData:
        raise DomainError("Token inválido ou expirado", 401) from None
    user = repository.require(User, user_id)
    if not hmac.compare_digest(tag, session_tag(user, key)):
        raise DomainError("Sessão encerrada", 401)
    if not user.active:
        raise DomainError("Usuário inativo", 403)
    return user


def authenticate(data):
    email = email_address(data.get("email"))
    password = data.get("password")
    if not isinstance(password, str) or not 1 <= len(password) <= 512:
        raise DomainError("Senha inválida")
    user = repository.user_for_email(email)
    if user is None or not user.check_password(password):
        raise DomainError("Credenciais inválidas", 401)
    if not user.active:
        raise DomainError("Usuário inativo", 403)
    return user


def save_user(user, fields):
    password = fields.pop("password", None)
    if password is not None:
        user.set_password(password)
    return repository.save(user, fields)
