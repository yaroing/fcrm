"""
Machine à états du cycle de vie d'un feedback (source de vérité unique).

Centraliser ici les transitions autorisées évite les incohérences entre
endpoints. La règle critique (pas de CLOTURE sans réponse) est vérifiée
dans la couche serializer/vue au Sprint 2, pas ici.
"""
from apps.core.enums import Status

# Transitions autorisées : état courant -> ensemble des états cibles permis.
ALLOWED_TRANSITIONS = {
    Status.RECU: {Status.EN_ANALYSE, Status.ASSIGNE},
    Status.EN_ANALYSE: {Status.ASSIGNE, Status.RECU},
    Status.ASSIGNE: {Status.TRAITE, Status.EN_ANALYSE},
    Status.TRAITE: {Status.CLOTURE, Status.EN_ANALYSE},
    Status.CLOTURE: {Status.ROUVERT},
    Status.ROUVERT: {Status.EN_ANALYSE, Status.ASSIGNE},
}


def can_transition(current: str, target: str) -> bool:
    return target in ALLOWED_TRANSITIONS.get(current, set())
