import click
from flask import Flask

from config import settings
from database import db
from middlewares.errors import register_errors
from models import repository
from routes.category_routes import category_bp
from routes.report_routes import report_bp
from routes.system import system_bp
from routes.task_routes import task_bp
from routes.user_routes import user_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(settings)
    db.init_app(app)
    register_errors(app)
    for blueprint in (task_bp, user_bp, category_bp, report_bp, system_bp):
        app.register_blueprint(blueprint)
    with app.app_context():
        db.create_all()

    @app.cli.command("set-password")
    @click.argument("email")
    @click.password_option()
    def reset_password(email, password):
        """Defina uma nova senha local para uma conta legada."""
        user = repository.user_for_email(email)
        if user is None or not 4 <= len(password) <= 512:
            raise click.ClickException("Conta inexistente ou tamanho de senha inválido")
        user.set_password(password)
        db.session.commit()
        click.echo("Senha atualizada")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host=settings.HOST, port=settings.PORT)
