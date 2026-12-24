from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException

from database import db
from services.errors import DomainError


def register_errors(app):
    @app.errorhandler(DomainError)
    def domain(error):
        db.session.rollback()
        return {"error": str(error)}, error.status

    @app.errorhandler(IntegrityError)
    def conflict(error):
        db.session.rollback()
        return {"error": "Conflito com dados cadastrados"}, 409

    @app.errorhandler(HTTPException)
    def http_error(error):
        result = error.get_response()
        result.data = app.json.dumps({"error": error.name})
        result.content_type = "application/json"
        return result

    @app.errorhandler(Exception)
    def unexpected(error):
        db.session.rollback()
        app.logger.error("Falha interna em %s", type(error).__name__)
        return {"error": "Erro interno"}, 500
