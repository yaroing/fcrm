"""Configuration pytest partagée."""
import pytest


@pytest.fixture(autouse=True)
def _clear_cache():
    """
    Réinitialise le cache entre chaque test pour que les compteurs de throttling
    (AnonRateThrottle) ne s'accumulent pas et ne provoquent pas de 429 parasites.
    """
    from django.core.cache import cache

    cache.clear()
    yield
    cache.clear()
