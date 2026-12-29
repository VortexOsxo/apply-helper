from .apply_questions import apply_questions_bp
from .auth import auth_bp
from .companies import companies_bp
from .health import health_bp
from .job_postings import job_postings_bp


def register_blueprints(app):
    app.register_blueprint(apply_questions_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(companies_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(job_postings_bp)


__all__ = ["register_blueprints"]
