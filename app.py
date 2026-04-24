from flask import Flask

from api import register_blueprints
from config import get_config
from infra import db
from infra.logger import configure_logging
from infra.redis_client import initialize_redis
from models import CharacterAsset, Project, ProjectCharacter, Template, User
from utils.response import error_response


def create_app(config_overrides: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(get_config())
    if config_overrides:
        app.config.update(config_overrides)

    configure_logging(app)
    db.init_app(app)
    initialize_redis(app)
    register_blueprints(app)
    register_error_handlers(app)

    return app


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(404)
    def handle_404(_error):
        return error_response("Resource not found", status_code=404)

    @app.errorhandler(405)
    def handle_405(_error):
        return error_response("Method not allowed", status_code=405)

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        app.logger.exception("Unhandled application error", exc_info=error)
        return error_response("Internal server error", status_code=500)


app = create_app()


if __name__ == "__main__":
    app.run(host=app.config["APP_HOST"], port=app.config["APP_PORT"], debug=app.config["DEBUG"])
