"""Dados locais de demonstração. Nunca apaga registros existentes."""

import os
import secrets
from datetime import timedelta

from app import app
from database import db
from models import Category, Task, User
from utils.clock import utc_now


def seed_data():
    with app.app_context(), db.session.begin():
        if any(
            db.session.scalar(db.select(model.id).limit(1)) is not None
            for model in (Task, User, Category)
        ):
            print("Dados existentes preservados.")
            return
        u1 = User(name="João Silva", email="joao@email.com", role="admin")
        u2 = User(name="Maria Santos", email="maria@email.com", role="user")
        u3 = User(name="Pedro Oliveira", email="pedro@email.com", role="manager")
        for user in (u1, u2, u3):
            user.set_password(os.getenv("SEED_PASSWORD") or secrets.token_urlsafe())
            db.session.add(user)
        c1 = Category(name="Backend", description="Tarefas de backend", color="#3498db")
        c2 = Category(
            name="Frontend", description="Tarefas de frontend", color="#2ecc71"
        )
        c3 = Category(
            name="DevOps", description="Tarefas de infraestrutura", color="#e74c3c"
        )
        c4 = Category(name="Bug", description="Correção de bugs", color="#e67e22")
        db.session.add_all([c1, c2, c3, c4])
        db.session.flush()
        now = utc_now()
        tasks_data = [
            {
                "title": "Implementar autenticação JWT",
                "description": "Adicionar autenticação real com JWT",
                "status": "pending",
                "priority": 1,
                "user_id": u1.id,
                "category_id": c1.id,
                "due_date": now - timedelta(days=3),
            },
            {
                "title": "Criar tela de login",
                "description": "Tela de login responsiva",
                "status": "in_progress",
                "priority": 2,
                "user_id": u2.id,
                "category_id": c2.id,
                "due_date": now + timedelta(days=5),
            },
            {
                "title": "Configurar CI/CD",
                "description": "Pipeline com GitHub Actions",
                "status": "done",
                "priority": 2,
                "user_id": u3.id,
                "category_id": c3.id,
                "tags": "devops,ci,github",
            },
            {
                "title": "Corrigir bug no filtro de busca",
                "description": "Filtro não funciona com caracteres especiais",
                "status": "pending",
                "priority": 1,
                "user_id": u1.id,
                "category_id": c4.id,
                "due_date": now - timedelta(days=1),
            },
            {
                "title": "Adicionar paginação na API",
                "description": "Endpoints retornam todos os registros",
                "status": "pending",
                "priority": 3,
                "user_id": u1.id,
                "category_id": c1.id,
                "due_date": now + timedelta(days=10),
            },
            {
                "title": "Escrever testes unitários",
                "description": "Cobertura mínima de 80%",
                "status": "pending",
                "priority": 2,
                "user_id": u2.id,
                "category_id": c1.id,
            },
            {
                "title": "Documentar API com Swagger",
                "description": "Gerar documentação automática",
                "status": "cancelled",
                "priority": 4,
                "user_id": u3.id,
                "category_id": c1.id,
            },
            {
                "title": "Refatorar models",
                "description": "Melhorar organização dos models",
                "status": "in_progress",
                "priority": 3,
                "user_id": u2.id,
                "category_id": c1.id,
                "tags": "refactor,tech-debt",
            },
            {
                "title": "Configurar monitoramento",
                "description": "Prometheus + Grafana",
                "status": "pending",
                "priority": 4,
                "user_id": u3.id,
                "category_id": c3.id,
                "due_date": now + timedelta(days=20),
            },
            {
                "title": "Melhorar validações de input",
                "description": "Usar marshmallow ou pydantic",
                "status": "pending",
                "priority": 3,
                "user_id": u1.id,
                "category_id": c1.id,
                "tags": "improvement,validation",
            },
        ]
        db.session.add_all([Task(**item) for item in tasks_data])
    print("Seed criado com 3 usuários, 4 categorias e 10 tarefas.")


if __name__ == "__main__":
    seed_data()
