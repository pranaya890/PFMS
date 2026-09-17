"""
Test settings: in-memory SQLite, fast password hashing, console email.
Overrides the PostgreSQL database so tests can run anywhere.

Set TEST_DB_FILE=/path/to/file.sqlite3 to use a persistent file instead
of the ephemeral :memory: database (useful for local smoke runs).
"""

import os

from .base import *

ALLOWED_HOSTS = ["*"]

DEBUG = True

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.environ.get("TEST_DB_FILE", ":memory:"),
    }
}

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

CELERY_TASK_ALWAYS_EAGER = True

CELERY_TASK_EAGER_PROPAGATES = True