"""Contratos HTTP ponta a ponta. Cada processo recebe sua própria cópia descartável."""

import argparse
import http.client
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATRIX = json.loads(Path(__file__).with_name("routes.json").read_text(encoding="utf8"))
HOST = "127.0.0.1"


def normalize(path):
    return re.sub(r"/\d+(?=/|$)", "/{id}", path.split("?")[0])


@contextmanager
def server(project, legacy):
    source = (legacy or ROOT) / project
    with tempfile.TemporaryDirectory(prefix="refactor-arch-") as tmp:
        folder = Path(tmp)
        for name in (
            "app.py",
            "database.py",
            "seed.py",
            "controllers.py",
            "models.py",
            "src",
            "config",
            "controllers",
            "middlewares",
            "models",
            "routes",
            "services",
            "utils",
            "views",
        ):
            path = source / name
            if path.is_dir():
                shutil.copytree(
                    path,
                    folder / name,
                    ignore=shutil.ignore_patterns("__pycache__", "*.db*"),
                )
            elif path.is_file():
                shutil.copyfile(path, folder / name)
        with socket.socket() as sock:
            sock.bind((HOST, 0))
            port = sock.getsockname()[1]
        env = dict(
            os.environ,
            HOST=HOST,
            PORT=str(port),
            ADMIN_TOKEN=secrets.token_urlsafe(),
            SECRET_KEY=secrets.token_urlsafe(),
            SEED_PASSWORD=secrets.token_urlsafe(),
            ALLOW_DB_RESET="1",
            DATABASE=str(folder / "test.db"),
            PYTHONDONTWRITEBYTECODE="1",
            DATABASE_URL="sqlite:///" + (folder / "tasks.db").as_posix(),
        )
        if (source / "package.json").exists():
            env["NODE_PATH"] = str(source / "node_modules")
            cmd = ["node", "src/app.js"]
            if legacy:
                # O legado fixa a porta e expõe a rede. Restrinja o listener a loopback.
                cmd = [
                    "node",
                    "-e",
                    """
const server = require('node:http').Server.prototype;
const listen = server.listen;
server.listen = function(port, cb) {
    return listen.call(this, Number(process.env.PORT), '127.0.0.1', cb);
};
require('./src/app');
""",
                ]
        else:
            venv = (source if legacy else ROOT) / ".venv"
            exe = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            python = str(exe) if exe.is_file() else sys.executable
            cmd = [python, "app.py"]
            if legacy:
                cmd = [
                    python,
                    "-c",
                    f"from app import app; app.run(port={port},debug=False,use_reloader=False)",
                ]
            if (folder / "seed.py").exists():
                for _ in range(1 if legacy else 2):
                    subprocess.run(
                        [python, "seed.py"],
                        env=env,
                        cwd=folder,
                        check=True,
                        stdout=subprocess.DEVNULL,
                        timeout=25,
                    )
        with (folder / "server.log").open("wb") as log:
            process = subprocess.Popen(cmd, cwd=folder, env=env, stdout=log, stderr=log)
            try:
                for _ in range(200):
                    if process.poll() is not None:
                        raise RuntimeError(
                            f"{project} encerrou no boot (código {process.returncode})"
                        )
                    try:
                        with socket.create_connection((HOST, port), timeout=0.3):
                            break
                    except OSError:
                        time.sleep(0.05)
                else:
                    raise TimeoutError(f"{project} sem resposta")
                print(f"\n{project} | boot OK | banco temporário")
                yield Client(port, env, bool(legacy))
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()
                if not legacy:
                    output = (folder / "server.log").read_bytes()
                    for secret in (
                        env["ADMIN_TOKEN"],
                        env["SECRET_KEY"],
                        env["SEED_PASSWORD"],
                        "4111222233334444",
                    ):
                        assert secret.encode() not in output, "Dados sensíveis nos logs"


def redact(value):
    if isinstance(value, dict):
        return {
            key: "••••••"
            if key.lower()
            in {
                "senha",
                "password",
                "card",
                "pwd",
                "authorization",
                "x-admin-token",
                "token",
            }
            else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


class Client:
    def __init__(self, port, env, legacy):
        self.port, self.legacy = port, legacy
        self.admin = {"X-Admin-Token": env["ADMIN_TOKEN"]}
        self.password = env["SEED_PASSWORD"]
        self.called = set()
        self.count = 0
        self.trace = []

    def __call__(self, method, path, body=None, expected=200, headers=None):
        conn = http.client.HTTPConnection(HOST, self.port, timeout=8)
        try:
            payload = json.dumps(body) if body is not None else None
            start = time.perf_counter()
            conn.request(
                method,
                path,
                payload,
                {"Content-Type": "application/json", **(headers or {})},
            )
            res = conn.getresponse()
            text = res.read().decode()
            print(f"  {res.status}  {method:6} {path}")
            assert res.status == expected, (
                f"{method} {path} esperava {expected}, recebeu {res.status}"
            )
            if res.status < 300:
                self.called.add(method + " " + normalize(path))
            self.count += 1
            if "application/json" in res.getheader("Content-Type", ""):
                if not self.legacy:
                    assert not re.search(
                        r'"(senha|password|secret_key|db_path|pass)"\s*:',
                        text,
                        re.IGNORECASE,
                    )
                result = json.loads(text)
            else:
                result = text
            if not self.legacy:
                self.trace.append(
                    redact(
                        {
                            "method": method,
                            "path": path,
                            "status": res.status,
                            "expected": expected,
                            "ms": round((time.perf_counter() - start) * 1000, 1),
                            "request": {"headers": headers or {}, "body": body},
                            "response": result,
                        }
                    )
                )
            return result
        finally:
            conn.close()


def store(call):
    assert call("GET", "/")["versao"] == "1.0.0"
    assert call("GET", "/health")["counts"]["produtos"] == 10
    assert len(call("GET", "/produtos")["dados"]) == 10
    product = {
        "nome": "Livro Teste",
        "preco": 12.5,
        "estoque": 5,
        "categoria": "livros",
    }
    pid = call("POST", "/produtos", product, 201)["dados"]["id"]
    product_path = f"/produtos/{pid}"
    call("PUT", product_path, dict(product, preco=15))
    assert call("GET", product_path)["dados"]["preco"] == 15
    assert (
        call("GET", "/produtos/busca?q=Livro&preco_min=10&preco_max=20")["total"] == 1
    )
    account = {"email": "ana@example.org", "senha": call.password}
    uid = call("POST", "/usuarios", dict(account, nome="Ana"), 201)["dados"]["id"]
    assert len(call("GET", "/usuarios")["dados"]) == 4
    assert call("GET", f"/usuarios/{uid}")["dados"]["nome"] == "Ana"
    assert call("POST", "/login", account)["dados"]["id"] == uid
    call("POST", "/login", dict(account, senha="incorreta"), 401)
    item = {"produto_id": pid, "quantidade": 2}
    order = {"usuario_id": uid, "itens": [item]}
    if not call.legacy:
        call("PUT", product_path, dict(product, categoria="desconhecida"), 400)
        call("POST", "/pedidos", dict(order, itens=[item] * 3), 400)
        call("POST", "/pedidos", dict(order, itens=[dict(item, quantidade=-1)]), 400)
        # Uma segunda linha inválida precisa desfazer também a reserva da primeira.
        before = call("GET", "/produtos/1")["dados"]["estoque"]
        call(
            "POST",
            "/pedidos",
            dict(
                order,
                itens=[{"produto_id": 1, "quantidade": 1}, dict(item, quantidade=6)],
            ),
            400,
        )
        assert call("GET", "/produtos/1")["dados"]["estoque"] == before
        assert call("GET", "/pedidos")["dados"] == []
        assert call("GET", product_path)["dados"]["estoque"] == 5
        call("GET", "/produtos/busca?preco_max=x", expected=400)
        assert call("GET", "/produtos/busca?preco_max=0")["total"] == 0
        call("POST", "/usuarios", dict(account, nome="Ana"), 409)
        call("POST", "/produtos", dict(product, nome="Livro d'arte"), 201)
        assert call("GET", "/produtos/busca?q=d%27arte")["total"] == 1
    result = call("POST", "/pedidos", order, 201)["dados"]
    assert result["total"] == 30
    assert call("GET", product_path)["dados"]["estoque"] == 3
    call("PUT", f"/pedidos/{result['pedido_id']}/status", {"status": "aprovado"})
    assert (
        call("GET", "/pedidos")["dados"][0]["itens"][0]["produto_nome"]
        == product["nome"]
    )
    assert call("GET", f"/pedidos/usuario/{uid}")["dados"][0]["status"] == "aprovado"
    assert call("GET", "/relatorios/vendas")["dados"]["faturamento_bruto"] == 30
    call("DELETE", product_path)
    call("GET", product_path, expected=404)
    if not call.legacy:
        call("POST", "/admin/reset-db", expected=403)
        call("POST", "/admin/query", {"sql": "SELECT 1"}, 403)
        call("POST", "/admin/query", {"sql": "SELECT 2"}, 400, call.admin)
    assert call("POST", "/admin/query", {"sql": "SELECT 1"}, headers=call.admin)[
        "dados"
    ] == [{"1": 1}]
    assert call("POST", "/admin/reset-db", headers=call.admin)["sucesso"]
    assert not any(call("GET", "/health")["counts"].values())


def lms(call):
    report = "/api/admin/financial-report"
    checkout = "/api/checkout"
    student = {
        "usr": "Ana",
        "eml": "ana@example.org",
        "pwd": call.password,
        "c_id": 2,
        "card": "4111222233334444",
    }

    def courses():
        return {row["course"]: row for row in call("GET", report, headers=call.admin)}

    if not call.legacy:
        call("GET", report, expected=403)
        call("DELETE", "/api/users/1", expected=403)
        call("POST", checkout, dict(student, card=1234), 400)
        call("POST", checkout, dict(student, c_id=0), 400)
    assert courses()["Docker"]["students"] == []
    call("POST", checkout, dict(student, c_id=999), 404)
    assert call("POST", checkout, student)["enrollment_id"] == 2
    assert courses()["Docker"] == {
        "course": "Docker",
        "revenue": 497,
        "students": [{"student": "Ana", "paid": 497}],
    }
    call("POST", checkout, dict(student, card="5111222233334444"), 400)
    assert courses()["Docker"]["revenue"] == 497
    call("DELETE", "/api/users/2", headers=call.admin)
    if not call.legacy:
        assert courses()["Docker"]["students"] == []
        call("DELETE", "/api/users/2", expected=404, headers=call.admin)


def tasks(call):
    assert call("GET", "/")["message"] == "Task Manager API"
    assert call("GET", "/health")["status"] == "ok"
    assert len(call("GET", "/tasks")) == 10
    assert len(call("GET", "/users")) == 3
    assert len(call("GET", "/categories")) == 4
    credentials = {"email": "bia@example.org", "password": call.password}
    user = dict(credentials, name="Bia")
    uid = call("POST", "/users", user, 201)["id"]
    target = f"/users/{uid}"
    call("POST", "/users", user, 409)
    call("POST", "/login", dict(credentials, password="incorreta"), 401)
    login = call("POST", "/login", credentials)
    assert login["user"]["id"] == uid
    auth = {"Authorization": "Bearer " + login["token"]}
    if not call.legacy:
        call("PUT", target, {"name": "Outro"}, 401)
        call("PUT", target, {"role": "admin"}, 403, auth)
        call("POST", "/users", dict(user, role="admin", email="novo@example.org"), 403)
        call("GET", "/tasks/search?priority=x", expected=400)
        call("POST", "/tasks", {"title": "Teste", "priority": False}, 400)
    assert call("PUT", target, {"name": "Beatriz"}, headers=auth)["name"] == "Beatriz"
    cid = call("POST", "/categories", {"name": "QA"}, 201)["id"]
    category = f"/categories/{cid}"
    assert call("PUT", category, {"color": "#00AA11"})["color"] == "#00AA11"
    task = {
        "title": "Verificar filtros",
        "due_date": "2001-01-01",
        "user_id": uid,
        "category_id": cid,
        "priority": 2,
        "tags": ["http", "qa"],
    }
    tid = call("POST", "/tasks", task, 201)["id"]
    task_path = f"/tasks/{tid}"
    assert call("GET", task_path)["overdue"] is True
    found = call(
        "GET", f"/tasks/search?q=Verificar&user_id={uid}&priority=2&status=pending"
    )
    assert len(found) == 1 and found[0]["tags"] == ["http", "qa"]
    assert call("GET", target)["tasks"][0]["id"] == tid
    assert call("GET", target + "/tasks")[0]["overdue"]
    updated = call("PUT", task_path, {"status": "done"})
    assert updated["title"] == task["title"] and updated["status"] == "done"
    assert call("GET", task_path)["overdue"] is False
    stats = call("GET", "/tasks/stats")
    assert stats["total"] == 11 and stats["done"] == 2 and stats["overdue"] == 2
    summary = call("GET", "/reports/summary")
    assert summary["overview"] == {
        "total_tasks": 11,
        "total_categories": 5,
        "total_users": 4,
    }
    assert summary["tasks_by_status"]["done"] == 2
    assert call("GET", f"/reports/user/{uid}")["statistics"]["completion_rate"] == 100
    call("DELETE", task_path)
    call("GET", task_path, expected=404)
    call("DELETE", category)
    if not call.legacy:
        call("PUT", "/users/1", {"name": "Outro"}, 403, auth)
        credentials["password"] = secrets.token_urlsafe()
        call("PUT", target, {"password": credentials["password"]}, headers=auth)
        call("PUT", target, {"name": "Sem sessão"}, 401, auth)
        auth = {
            "Authorization": "Bearer " + call("POST", "/login", credentials)["token"]
        }
    call("DELETE", target, headers=auth)
    call("GET", target, expected=404)


CHECKS = {
    "code-smells-project": store,
    "ecommerce-api-legacy": lms,
    "task-manager-api": tasks,
}


def run_project(project, legacy=None):
    if not __debug__:
        raise RuntimeError("Ative as asserções do Python para executar os testes")
    with server(project, legacy) as call:
        CHECKS[project](call)
        missing = set(MATRIX[project]) - call.called
        assert not missing, f"Rotas sem sucesso HTTP: {missing}"
        print(
            f"  OK · {len(call.called)}/{len(MATRIX[project])} contratos · {call.count} requisições"
        )
        return call


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--legacy",
        type=Path,
        help="Cópia da revisão original, com dependências instaladas",
    )
    parser.add_argument("--project", choices=list(MATRIX))
    options = parser.parse_args()
    total = count = 0
    for project in CHECKS:
        if options.project and project != options.project:
            continue
        call = run_project(project, options.legacy and options.legacy.resolve())
        total += len(call.called)
        count += call.count
    print(f"\nOK · {total} contratos · {count} requisições")


if __name__ == "__main__":
    main()
