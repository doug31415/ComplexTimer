from flask import Flask

from .config import Config
from .errors import register_error_handlers
from .extensions import db, migrate
from .features.health import bp as health_bp
# (noqa: F401 so migrations can see the tables)
from .features.users import models  # noqa: F401



def create_app(config_class=Config) -> Flask:
    """Application factory: builds and wires up a fresh Flask app."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(health_bp, url_prefix='/api')

    register_error_handlers(app)

    return app
