"""
Réglages communs à tous les environnements.
Les valeurs sensibles sont lues depuis l'environnement (.env).
"""
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv
import os

# backend/
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Charge .env s'il existe (utile hors Docker ; en Docker, env_file s'en charge)
load_dotenv(BASE_DIR.parent / ".env")


def env(key, default=None):
    return os.environ.get(key, default)


def env_bool(key, default=False):
    return str(env(key, default)).lower() in ("1", "true", "yes", "on")


def env_list(key, default=""):
    raw = env(key, default) or ""
    return [item.strip() for item in raw.split(",") if item.strip()]


# --- Sécurité de base -----------------------------------------------------
SECRET_KEY = env("DJANGO_SECRET_KEY", "dev-insecure-change-me")
DEBUG = env_bool("DJANGO_DEBUG", False)
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")

# Clé de chiffrement des champs personnels (django-encrypted-model-fields)
FIELD_ENCRYPTION_KEY = env("FIELD_ENCRYPTION_KEY", "")

# --- Applications ---------------------------------------------------------
DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

THIRD_PARTY_APPS = [
    "rest_framework",
    "rest_framework_simplejwt",
    "corsheaders",
    "django_filters",
    "drf_spectacular",
    "django_celery_beat",
]

LOCAL_APPS = [
    "apps.core",
    "apps.accounts",
    "apps.programs",
    "apps.classification",
    "apps.feedbacks",
    "apps.notifications",
    "apps.psea",
    "apps.dashboard",
    "apps.reporting",
    "apps.webhooks",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# --- Base de données ------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env("POSTGRES_DB", "fcrm"),
        "USER": env("POSTGRES_USER", "fcrm"),
        "PASSWORD": env("POSTGRES_PASSWORD", "fcrm"),
        "HOST": env("POSTGRES_HOST", "db"),
        "PORT": env("POSTGRES_PORT", "5432"),
    }
}

# --- Utilisateur personnalisé --------------------------------------------
AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# --- Internationalisation -------------------------------------------------
LANGUAGE_CODE = "fr"
LANGUAGES = [("fr", "Français"), ("en", "English"), ("ha", "Hausa")]
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# --- Fichiers statiques / media ------------------------------------------
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Django 5 : configuration unifiée des stockages (remplace STATICFILES_STORAGE).
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Django REST Framework ------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_PAGINATION_CLASS": "apps.core.pagination.DefaultPagination",
    "PAGE_SIZE": 20,
    "DEFAULT_FILTER_BACKENDS": (
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_THROTTLE_CLASSES": (
        "rest_framework.throttling.AnonRateThrottle",
    ),
    "DEFAULT_THROTTLE_RATES": {
        # Limite les soumissions publiques anonymes (anti-abus du formulaire).
        "anon": "60/min",
        # Limite les tentatives de connexion par IP (anti-force brute).
        "login": "10/min",
    },
}

# --- JWT ------------------------------------------------------------------
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": False,
    "AUTH_HEADER_TYPES": ("Bearer",),
}

# --- drf-spectacular (OpenAPI) -------------------------------------------
SPECTACULAR_SETTINGS = {
    "TITLE": "FCRM Humanitarian Feedback Platform API",
    "DESCRIPTION": "API REST du mécanisme de feedback communautaire (FCRM).",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
}

# --- CORS -----------------------------------------------------------------
CORS_ALLOWED_ORIGINS = env_list(
    "CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://localhost"
)
CSRF_TRUSTED_ORIGINS = CORS_ALLOWED_ORIGINS

# --- Celery / Redis -------------------------------------------------------
# Cache partagé (Redis) — indispensable pour que le throttling DRF soit cohérent
# entre les workers Gunicorn (un cache mémoire local n'est pas partagé).
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": env("REDIS_CACHE_URL", "redis://redis:6379/2"),
    }
}

CELERY_BROKER_URL = env("CELERY_BROKER_URL", "redis://redis:6379/0")
CELERY_RESULT_BACKEND = env("CELERY_RESULT_BACKEND", "redis://redis:6379/1")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE

# Tâches planifiées (synchronisées en base par django_celery_beat au démarrage).
from celery.schedules import crontab  # noqa: E402

CELERY_BEAT_SCHEDULE = {
    "check-sla-overdue-hourly": {
        "task": "apps.core.tasks.check_sla_overdue",
        "schedule": 3600.0,  # toutes les heures
    },
    "purge-expired-data-daily": {
        "task": "apps.core.tasks.purge_expired_data",
        "schedule": crontab(hour=3, minute=0),  # chaque jour à 03h00
    },
}

# --- Paramètres métier FCRM ----------------------------------------------
DEFAULT_ORG_NAME = env("DEFAULT_ORG_NAME", "ONG Demo")
DEFAULT_ORG_SLUG = env("DEFAULT_ORG_SLUG", "ong-demo")
NOTIFICATIONS_MODE = env("NOTIFICATIONS_MODE", "SIMULATED")
DATA_RETENTION_MONTHS = int(env("DATA_RETENTION_MONTHS", "24"))

# Email expéditeur et objet des notifications (mode REAL).
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "fcrm@ong-demo.org")
NOTIFICATION_EMAIL_SUBJECT = env("NOTIFICATION_EMAIL_SUBJECT", "Notification FCRM")

# Pièces jointes : taille max (5 Mo) et types autorisés.
ATTACHMENT_MAX_SIZE = int(env("ATTACHMENT_MAX_SIZE", str(5 * 1024 * 1024)))
ATTACHMENT_ALLOWED_TYPES = env_list(
    "ATTACHMENT_ALLOWED_TYPES",
    "image/jpeg,image/png,image/gif,image/webp,application/pdf",
)

# Comptes de démonstration (lus par la commande seed_demo)
SEED_ENABLED = env_bool("SEED_ENABLED", False)
DEMO_ADMIN_USERNAME = env("DEMO_ADMIN_USERNAME", "admin")
DEMO_ADMIN_EMAIL = env("DEMO_ADMIN_EMAIL", "admin@ong-demo.org")
DEMO_ADMIN_PASSWORD = env("DEMO_ADMIN_PASSWORD", "Admin12345!")
DEMO_DEFAULT_PASSWORD = env("DEMO_DEFAULT_PASSWORD", "Demo12345!")

# --- Logs ------------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {"format": "[{levelname}] {name}: {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "simple"},
    },
    "root": {"handlers": ["console"], "level": "INFO"},
    "loggers": {
        # Canal dédié aux actions sensibles (audit / sécurité).
        "fcrm.audit": {"handlers": ["console"], "level": "INFO", "propagate": False},
    },
}
