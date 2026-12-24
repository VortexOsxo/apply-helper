from .auth import auth_bp
from .health import health_bp


def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(health_bp)


__all__ = ["register_blueprints"]
