from flask import Flask, request

from .config import Config
from .errors import ApiError, register_error_handlers
from .extensions import db, migrate
from .features.health import bp as health_bp

# (noqa: F401 so migrations can see the tables)
from .features.users import models  # noqa: F401

from .features.auth import bp as auth_bp
from .features.auth import models as autn_models



def create_app(config_class=Config) -> Flask:
    """Application factory: builds and wires up a fresh Flask app."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(health_bp, url_prefix='/api')
    app.register_blueprint(auth_bp, url_prefix='/api/auth')

    register_error_handlers(app)

    @app.before_request
    def require_csrf_header():
        if request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            if request.headers.get('X-Requested-With') != 'fetch':
                raise ApiError(403, 'csrf_failed', 'Missing required header.')

        return app
