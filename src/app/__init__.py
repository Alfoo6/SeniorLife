from pathlib import Path
from zoneinfo import ZoneInfo

from flask import Flask, current_app, g, redirect, render_template, request, url_for
from flask_login.mixins import AnonymousUserMixin
from flask_wtf.csrf import CSRFError
from sqlalchemy.exc import IntegrityError, OperationalError
from werkzeug.exceptions import HTTPException

from .config import DevelopmentConfig, environment_config
from .extensions import csrf, db, login_manager, migrate
from .factories.alert_factory import AlertFactory
from .forms.auth import LogoutForm
from .interfaces.clock import SystemClock
from .persistence import configure_persistence
from .services.activities import ActivityService
from .services.alerts import AlertService
from .services.auth import AuthService
from .services.errors import DomainError
from .services.measurements import MeasurementService
from .services.medical_records import MedicalRecordService
from .services.medication import MedicationService
from .services.monitoring import MonitoringService
from .services.notifications import InAppNotificationStrategy
from .services.profile import ProfileService
from .services.queries import QueryService
from .services.social import SocialService
from .services.visits import VisitService
from .simulators.manual_wearable import ManualWearableSimulator


def create_app(config=None, *, clock=None) -> Flask:
    app = Flask(__name__, instance_path=str(Path(__file__).resolve().parents[2] / "instance"))
    app.config.from_object(DevelopmentConfig)
    app.config.update(environment_config())
    if config:
        app.config.update(config)
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("Defineix SENIORLIFE_SECRET_KEY abans d'arrencar SeniorLife.")
    ZoneInfo(app.config["TIMEZONE"])
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    with app.app_context():
        from . import models  # noqa: F401

        sessions = configure_persistence(db.engine)
    app_clock = clock or SystemClock()
    alerts = AlertService(sessions, app_clock, AlertFactory(), InAppNotificationStrategy())
    app.extensions["seniorlife"] = {
        "sessions": sessions,
        "clock": app_clock,
        "auth": AuthService(sessions),
        "profile": ProfileService(sessions, app_clock),
        "records": MedicalRecordService(sessions, app_clock),
        "medication": MedicationService(sessions, app_clock),
        "monitoring": MonitoringService(sessions, app_clock),
        "measurements": MeasurementService(sessions, app_clock, ManualWearableSimulator(), alerts),
        "alerts": alerts,
        "queries": QueryService(sessions),
        "visits": VisitService(sessions, app_clock),
        "activities": ActivityService(sessions, app_clock),
        "social": SocialService(sessions, app_clock),
    }

    @login_manager.user_loader
    def load_user(user_id):
        try:
            user_id = int(user_id)
        except (ValueError, TypeError):
            return None
        # Cache an anonymous identity before a failing load. Error templates and
        # after_request must not retry the same database query during a lock.
        g._login_user = AnonymousUserMixin()
        # LoginManager is shared by factories. Never capture the last-created
        # application here: that crosses databases and can reopen a disposed pool.
        return current_app.extensions["seniorlife"]["auth"].load_user(user_id)

    @login_manager.unauthorized_handler
    def unauthorized():
        return redirect(url_for("auth.login"))

    from .controllers import (
        activities,
        auth,
        contacts,
        core,
        health,
        medical,
        medical_records,
        medication,
        messages,
        visits,
    )

    app.register_blueprint(auth.bp)
    app.register_blueprint(core.bp)
    app.register_blueprint(medical_records.bp)
    app.register_blueprint(medical.bp)
    app.register_blueprint(medication.bp)
    app.register_blueprint(visits.bp)
    app.register_blueprint(health.bp)
    app.register_blueprint(activities.bp)
    app.register_blueprint(contacts.bp)
    app.register_blueprint(messages.bp)

    @app.template_filter("local_time")
    def local_time(value):
        return (
            value.astimezone(ZoneInfo("Europe/Madrid")).strftime("%d/%m/%Y · %H:%M %z")
            if value
            else "Sense concertar"
        )

    @app.context_processor
    def shared_context():
        return {"logout_form": LogoutForm()}

    @app.template_filter("visit_time")
    def visit_time(value):
        return (
            value.astimezone(ZoneInfo("Europe/Madrid")).strftime("%d/%m/%Y · %H:%M")
            if value
            else "Pendent de resposta"
        )

    @app.after_request
    def response_headers(response):
        if request.endpoint != "static":
            response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        return response

    def error_page(status, message):
        # A routing/CSRF error can occur before login_required loads identity.
        # Error rendering must never start a fresh database read.
        if "_login_user" not in g:
            g._login_user = AnonymousUserMixin()
        return render_template("errors/error.html", status=status, message=message), status

    @app.errorhandler(DomainError)
    def domain_error(error):
        return error_page(error.status_code, error.message)

    @app.errorhandler(CSRFError)
    def csrf_error(error):
        return error_page(400, "El formulari ha caducat. Torna a obrir-lo i prova-ho.")

    @app.errorhandler(OperationalError)
    def database_error(error):
        g._login_user = AnonymousUserMixin()
        app.logger.error("Error temporal de base de dades", exc_info=error)
        return error_page(503, "No podem desar ara. Torna-ho a provar d'aquí a un moment.")

    @app.errorhandler(IntegrityError)
    def conflict_error(error):
        return error_page(409, "Les dades entren en conflicte. Revisa-les i torna-ho a provar.")

    @app.errorhandler(HTTPException)
    def http_error(error):
        messages = {
            403: "No tens permís per fer aquesta acció.",
            404: "Aquest contingut no està disponible.",
        }
        return error_page(error.code, messages.get(error.code, "No s'ha pogut completar l'acció."))

    @app.errorhandler(500)
    def server_error(error):
        return error_page(500, "Hi ha hagut un problema. Torna-ho a provar més tard.")

    return app
