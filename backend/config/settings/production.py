"""Réglages de production : sécurité durcie, pas de valeurs par défaut permissives."""
from .base import *  # noqa: F401,F403
from .base import FIELD_ENCRYPTION_KEY, env, env_list

DEBUG = False
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "")

# En production, la clé de chiffrement DOIT être fournie explicitement.
if not FIELD_ENCRYPTION_KEY:
    raise RuntimeError(
        "FIELD_ENCRYPTION_KEY est obligatoire en production. "
        "Générez-la : python -c \"from cryptography.fernet import Fernet;"
        "print(Fernet.generate_key().decode())\""
    )

# --- Durcissement HTTPS/TLS (derrière Nginx + Let's Encrypt) --------------
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# Email réel via SMTP en production.
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = env("EMAIL_HOST", "")
EMAIL_PORT = int(env("EMAIL_PORT", "587"))
EMAIL_HOST_USER = env("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = True
