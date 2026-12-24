from flask import jsonify
from werkzeug.exceptions import HTTPException

from services.errors import DomainError


def register_errors(app):
    @app.errorhandler(DomainError)
    def domain_error(error):
        return jsonify(erro=str(error), sucesso=False), error.status

    @app.errorhandler(HTTPException)
    def http_error(error):
        response = error.get_response()
        response.data = app.json.dumps({"erro": error.name, "sucesso": False})
        response.content_type = "application/json"
        return response

    @app.errorhandler(Exception)
    def unexpected(error):
        app.logger.error("Falha interna em %s", type(error).__name__)
        return jsonify(erro="Erro interno", sucesso=False), 500
