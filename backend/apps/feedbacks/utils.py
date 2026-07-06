import secrets

from django.utils import timezone


def generate_tracking_code(prefix: str = "ONG") -> str:
    """
    Identifiant de suivi unique et lisible : PREFIX-AAAA-MMDD-XXXX.
    Le suffixe aléatoire (base36, 4 caractères) évite les collisions et
    n'expose aucune information séquentielle.
    """
    now = timezone.now()
    alphabet = "0123456789ABCDEFGHJKLMNPQRSTUVWXYZ"  # sans I/O pour la lisibilité
    suffix = "".join(secrets.choice(alphabet) for _ in range(4))
    return f"{prefix}-{now:%Y}-{now:%m%d}-{suffix}"
