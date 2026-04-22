"""Development settings — relaxed security, verbose errors."""
from .base import *  # noqa: F401,F403

DEBUG = True
ALLOWED_HOSTS = ["*"]

# Console email backend for dev (nothing actually sent).
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
