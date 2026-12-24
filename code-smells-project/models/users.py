from database import get_db
from services.errors import DomainError


def all_users():
    return [
        dict(row)
        for row in get_db().execute(
            "SELECT id,nome,email,tipo,criado_em FROM usuarios ORDER BY id"
        )
    ]


def find(user_id):
    row = (
        get_db()
        .execute(
            "SELECT id,nome,email,tipo,criado_em FROM usuarios WHERE id=?", (user_id,)
        )
        .fetchone()
    )
    if not row:
        raise DomainError("Usuário não encontrado", 404)
    return dict(row)


def by_email(email):
    return (
        get_db()
        .execute(
            "SELECT id,nome,email,tipo,senha FROM usuarios WHERE email=? COLLATE NOCASE",
            (email,),
        )
        .fetchone()
    )


def create(name, email, password_hash):
    with get_db() as db:
        db.execute("BEGIN IMMEDIATE")
        if by_email(email):
            raise DomainError("Email já cadastrado", 409)
        return db.execute(
            "INSERT INTO usuarios(nome,email,senha) VALUES (?,?,?)",
            (name, email, password_hash),
        ).lastrowid
