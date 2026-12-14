"""
Local development settings.
Uses SQLite by default — set DATABASE_URL in .env to use Postgres instead.
"""
from .base import *  # noqa: F401, F403
import dj_database_url
from decouple import config

DEBUG = True

ALLOWED_HOSTS = ["*"]

DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",  # noqa: F405
        conn_max_age=600,
    )
}

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
