import os
import secrets
import sqlite3

from flask import current_app, g
from werkzeug.security import generate_password_hash

from models.seed import PRODUCTS


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"], timeout=5)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def initialize():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, descricao TEXT,
            preco REAL CHECK(preco >= 0), estoque INTEGER CHECK(estoque >= 0),
            categoria TEXT, ativo INTEGER DEFAULT 1, criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, email TEXT UNIQUE COLLATE NOCASE,
            senha TEXT, tipo TEXT DEFAULT 'cliente', criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT, usuario_id INTEGER REFERENCES usuarios(id),
            status TEXT DEFAULT 'pendente', total REAL, criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS itens_pedido (
            id INTEGER PRIMARY KEY AUTOINCREMENT, pedido_id INTEGER REFERENCES pedidos(id),
            produto_id INTEGER, quantidade INTEGER CHECK(quantidade > 0), preco_unitario REAL
        );
    """)
    with db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("PRAGMA user_version").fetchone()[0] != 0:
            return
        # A versão 0 armazena senhas em claro. Uma única transação torna a conversão idempotente.
        for row in db.execute("SELECT id, senha FROM usuarios").fetchall():
            db.execute(
                "UPDATE usuarios SET senha=? WHERE id=?",
                (
                    generate_password_hash(row["senha"] or secrets.token_urlsafe()),
                    row["id"],
                ),
            )
        if (
            not db.execute("SELECT 1 FROM produtos LIMIT 1").fetchone()
            and not db.execute("SELECT 1 FROM usuarios LIMIT 1").fetchone()
        ):
            db.executemany(
                "INSERT INTO produtos(nome, descricao, preco, estoque, categoria) VALUES(?,?,?,?,?)",
                PRODUCTS,
            )
            accounts = [
                ("Admin", "admin@loja.com", "admin"),
                ("João Silva", "joao@email.com", "cliente"),
                ("Maria Santos", "maria@email.com", "cliente"),
            ]
            db.executemany(
                "INSERT INTO usuarios(nome,email,senha,tipo) VALUES(?,?,?,?)",
                [
                    (
                        name,
                        email,
                        generate_password_hash(
                            os.getenv("SEED_PASSWORD") or secrets.token_urlsafe()
                        ),
                        kind,
                    )
                    for name, email, kind in accounts
                ],
            )
        db.execute("PRAGMA user_version=1")
