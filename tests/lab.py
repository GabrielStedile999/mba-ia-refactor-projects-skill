"""Painel local para rodar os contratos em bancos descartáveis e inspecionar o HTTP."""

import argparse
import time
from datetime import UTC, datetime
from threading import Lock

from flask import Flask, request
from validate import CHECKS, run_project

app = Flask(__name__)
app.json.sort_keys = False
guard = Lock()
latest = None


def execute():
    global latest
    if not guard.acquire(blocking=False):
        return {
            "error": "Já há uma execução em andamento. Tente novamente em alguns segundos."
        }, 409
    try:
        start = time.perf_counter()
        projects = []
        for project in CHECKS:
            result = run_project(project)
            projects.append(
                {
                    "name": project,
                    "routes": len(result.called),
                    "requests": result.trace,
                }
            )
        latest = {
            "time": datetime.now(UTC).isoformat(),
            "duration": round(time.perf_counter() - start, 2),
            "projects": projects,
        }
        return latest
    except Exception:
        app.logger.exception("Validação interrompida")
        return {
            "error": "Falha nos testes. Veja o terminal do painel ou execute python tests/validate.py."
        }, 500
    finally:
        guard.release()


@app.after_request
def security(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; object-src 'none'; base-uri 'none'"
    )
    return response


@app.get("/")
def page():
    return app.send_static_file("index.html")


@app.get("/results")
def results():
    return latest or execute()


@app.post("/run")
def run():
    if request.headers.get("X-Run-Tests") != "1":
        return {"error": "Use o painel de testes."}, 403
    return execute()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3030)
    args = parser.parse_args()
    app.run(host=args.host, port=args.port, debug=False)
