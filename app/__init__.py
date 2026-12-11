import os

from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix
from flask_bootstrap import Bootstrap
from config import config_options
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_uploads import UploadSet, configure_uploads, IMAGES
from flask_migrate import Migrate


# Shared extension instances are initialized by the application factory.
login_manager = LoginManager()
login_manager.session_protection = "strong"
login_manager.login_view = "auth.login"
bootstrap = Bootstrap()
photos = UploadSet("photos", IMAGES)
db = SQLAlchemy()
migrate = Migrate()


def create_app(config_name=None):
    """Create and configure a Housify application instance."""
    config_name = config_name or os.environ.get("APP_ENV", "development")
    if config_name not in config_options:
        raise ValueError("APP_ENV must be development, test, or production.")

    app = Flask(__name__)
    # Railway terminates HTTPS at its trusted edge proxy. Respect one forwarded
    # scheme/host hop so generated URLs and secure-cookie handling agree.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
    app.config.from_object(config_options[config_name])
    config_options[config_name].init_app(app)

    # Railway volumes (or another persistent disk) should be mounted at
    # UPLOAD_FOLDER. Ensure the configured directory exists before uploads
    # are initialized. Local development continues to use app/static/photos.
    upload_folder = app.config["UPLOADED_PHOTOS_DEST"]
    os.makedirs(upload_folder, exist_ok=True)

    bootstrap.init_app(app)
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    from .main import main as main_blueprint
    from .auth import auth as auth_blueprint

    app.register_blueprint(main_blueprint)
    app.register_blueprint(auth_blueprint, url_prefix="/auth")

    configure_uploads(app, photos)

    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        return response

    return app
