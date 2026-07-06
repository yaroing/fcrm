"""Réglages de développement (DEBUG, CORS permissif, clé de chiffrement par défaut)."""
from .base import *  # noqa: F401,F403
from .base import FIELD_ENCRYPTION_KEY, env_bool

DEBUG = env_bool("DJANGO_DEBUG", True)

# En dev, on accepte tous les hôtes pour simplifier les tests réseau.
ALLOWED_HOSTS = ["*"]

# Le module django-encrypted-model-fields exige une clé. En dev on en fournit
# une par défaut si l'utilisateur n'en a pas généré (NE PAS faire en prod).
if not FIELD_ENCRYPTION_KEY:
    # Clé Fernet de développement uniquement (NE PAS réutiliser en production).
    FIELD_ENCRYPTION_KEY = "zbNR107iX00pDNRMvSufE2qEvNwWIF7Py8684VL4_Ag="

# Emails écrits dans la console en développement.
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
