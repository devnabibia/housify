import os
from urllib.parse import urlparse, urlunparse


def _database_url():
    """Return a SQLAlchemy-compatible database URL."""
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        return None
    # Some hosted Postgres providers still supply the legacy scheme.
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    return url


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOADED_PHOTOS_DEST = os.environ.get(
        "UPLOAD_FOLDER", os.path.join("app", "static", "photos")
    )
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True

    @staticmethod
    def init_app(app):
        pass


class ProdConfig(Config):
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True

    @staticmethod
    def init_app(app):
        if not os.environ.get("SECRET_KEY"):
            raise RuntimeError("SECRET_KEY must be set in production.")
        if not _database_url():
            raise RuntimeError("DATABASE_URL must be set in production.")


class TestConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SECRET_KEY = 'test-only-secret'
    SQLALCHEMY_DATABASE_URI = 'sqlite://'


class DevConfig(Config):
    DEBUG = True
    SECRET_KEY = os.environ.get("SECRET_KEY", "local-development-only-change-me")
    SQLALCHEMY_DATABASE_URI = _database_url() or "sqlite:///housify-dev.db"


config_options = {
    "development": DevConfig,
    "production": ProdConfig,
    "test": TestConfig,
}
