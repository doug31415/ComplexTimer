from flask import Flask

from .config import Config
from .features.health import bp as health_bp


def create_app(config_class=Config) -> Flask:
    """Application factory: builds and wires up a fresh Flask app."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    app.register_blueprint(health_bp, url_prefix='/api')

    return app