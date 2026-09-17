"""
Production settings.

Security flags are env-configurable so deployments can either terminate
TLS at a load balancer (recommended) or run plain HTTP on an isolated
network. See .env.example for the available flags.

Required env vars (from base): SECRET_KEY, ALLOWED_HOSTS.
"""

from .base import *

DEBUG = False

SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=True)

SESSION_COOKIE_SECURE = env.bool("SESSION_COOKIE_SECURE", default=SECURE_SSL_REDIRECT)

CSRF_COOKIE_SECURE = env.bool("CSRF_COOKIE_SECURE", default=SECURE_SSL_REDIRECT)

SECURE_BROWSER_XSS_FILTER = env.bool("SECURE_BROWSER_XSS_FILTER", default=True)

SECURE_CONTENT_TYPE_NOSNIFF = env.bool("SECURE_CONTENT_TYPE_NOSNIFF", default=True)

X_FRAME_OPTIONS = env("X_FRAME_OPTIONS", default="DENY")

SECURE_HSTS_SECONDS = env.int("SECURE_HSTS_SECONDS", default=31536000)

SECURE_HSTS_INCLUDE_SUBDOMAINS = env.bool(
    "SECURE_HSTS_INCLUDE_SUBDOMAINS", default=True
)

SECURE_HSTS_PRELOAD = env.bool("SECURE_HSTS_PRELOAD", default=True)