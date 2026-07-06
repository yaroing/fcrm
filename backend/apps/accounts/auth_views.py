"""Vue de login avec limitation de débit (anti-force brute)."""
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView


class ThrottledTokenObtainPairView(TokenObtainPairView):
    """
    Obtention du JWT, limitée par IP (scope « login ») pour freiner les
    tentatives de force brute. Taux configuré dans DEFAULT_THROTTLE_RATES.
    """

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"
