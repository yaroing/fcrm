"""
Routage racine de l'API FCRM.

Toutes les routes métier sont préfixées par /api/v1/ et déléguées aux apps.
La documentation OpenAPI est exposée via drf-spectacular.
"""
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.auth_views import ThrottledTokenObtainPairView
from apps.core.views import HealthCheckView

api_v1 = [
    # --- Authentification JWT --------------------------------------------
    path("auth/login/", ThrottledTokenObtainPairView.as_view(), name="auth-login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("auth/", include("apps.accounts.urls")),  # logout, me
    path("", include("apps.accounts.admin_urls")),  # admin/users

    # --- Modules métier (remplis au fil des sprints) ---------------------
    path("", include("apps.feedbacks.urls")),
    path("", include("apps.programs.urls")),
    path("", include("apps.classification.urls")),
    path("", include("apps.psea.urls")),
    path("", include("apps.dashboard.urls")),
    path("", include("apps.reporting.urls")),
    path("", include("apps.notifications.urls")),
    path("", include("apps.webhooks.urls")),
]

urlpatterns = [
    # NB : l'admin Django est sous /django-admin/ pour ne pas entrer en collision
    # avec les routes /admin/* de la SPA React (servies par Nginx en fallback).
    path("django-admin/", admin.site.urls),

    # Santé du service (utilisé pour les checks de déploiement)
    path("api/health/", HealthCheckView.as_view(), name="health"),

    # API v1
    path("api/v1/", include((api_v1, "api"), namespace="v1")),

    # Documentation OpenAPI
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/schema/swagger-ui/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]
