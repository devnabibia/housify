from flask import Flask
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
    config_name = config_name or __import__("os").environ.get("APP_ENV", "development")
    if config_name not in config_options:
        raise ValueError("APP_ENV must be development, test, or production.")

    app = Flask(__name__)
    app.config.from_object(config_options[config_name])
    config_options[config_name].init_app(app)

    bootstrap.init_app(app)
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    from .main import main as main_blueprint
    from .auth import auth as auth_blueprint

    app.register_blueprint(main_blueprint)
    app.register_blueprint(auth_blueprint, url_prefix="/auth")

    configure_uploads(app, photos)
    return app
