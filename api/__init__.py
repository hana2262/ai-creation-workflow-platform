from flask import Flask

from api.auth_api import auth_bp
from api.character_api import character_bp
from api.generation_api import generation_bp
from api.project_api import project_bp
from api.template_api import template_bp


def register_blueprints(app: Flask) -> None:
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(project_bp, url_prefix="/api/projects")
    app.register_blueprint(character_bp, url_prefix="/api/characters")
    app.register_blueprint(template_bp, url_prefix="/api/templates")
    app.register_blueprint(generation_bp, url_prefix="/api/generation")
