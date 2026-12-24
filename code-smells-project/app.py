from flask import Flask

from config import settings
from database import close_db, initialize
from middlewares.errors import register_errors
from routes.api import api


def create_app():
    app = Flask(__name__)
    app.config.from_object(settings)
    app.teardown_appcontext(close_db)
    register_errors(app)
    app.register_blueprint(api)
    with app.app_context():
        initialize()
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host=settings.HOST, port=settings.PORT)
