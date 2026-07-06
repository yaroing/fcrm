"""
Moteur de classification par règles (rule-based).

Choix rule-based (vs ML) : transparence, maintenance par des non-spécialistes,
fonctionnement sans données d'entraînement. Cf. §3.6 du dossier de conception.

Deux opérations :
  1. Détection de SENSIBILITÉ (priorité absolue) — déclenche l'isolation PSEA.
  2. Classification par TYPE — utilisée surtout quand le canal ne déclare pas
     de type (SMS) ; pour le web/agent le type déclaré par l'auteur prime.
"""
import unicodedata

from apps.core.enums import FeedbackType


def normalize(text: str) -> str:
    """Minuscule + suppression des accents pour une comparaison robuste."""
    text = (text or "").lower()
    text = unicodedata.normalize("NFKD", text)
    return "".join(c for c in text if not unicodedata.combining(c))


def _matches(keyword: str, normalized_text: str) -> bool:
    return normalize(keyword) in normalized_text


def detect_sensitive(message: str, organization, language: str | None = None):
    """
    Retourne (is_sensitive, matched_keyword|None).

    On teste TOUS les mots-clés sensibles actifs de l'organisation, toutes
    langues confondues (un message peut mélanger les langues).
    """
    from .models import Keyword

    norm = normalize(message)
    qs = Keyword.objects.filter(
        organization=organization, is_active=True, is_sensitive=True
    )
    for kw in qs:
        if _matches(kw.keyword, norm):
            return True, kw.keyword
    return False, None


def classify_type(message: str, organization, language: str | None = None) -> str:
    """
    Devine le type de feedback par scoring de mots-clés (non sensibles).
    Renvoie un FeedbackType ; PLAINTE par défaut si aucun mot-clé ne ressort.
    """
    from .models import Keyword

    norm = normalize(message)
    scores = {t: 0 for t in FeedbackType.values}

    qs = Keyword.objects.filter(
        organization=organization, is_active=True, is_sensitive=False
    ).exclude(category="")
    if language:
        qs = qs.filter(language=language)

    for kw in qs:
        if kw.category and _matches(kw.keyword, norm):
            scores[kw.category] += 1

    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return FeedbackType.PLAINTE  # défaut, à réviser manuellement
    return best


def classify(message: str, organization, language: str | None = None,
             declared_type: str | None = None) -> dict:
    """
    Classification complète d'un message.

    declared_type : type choisi par l'auteur (web/agent). S'il est fourni, il
    prime pour le type ; la détection de sensibilité s'applique dans tous les cas.
    """
    is_sensitive, matched = detect_sensitive(message, organization, language)
    feedback_type = declared_type or classify_type(message, organization, language)

    result = {
        "feedback_type": feedback_type,
        "is_sensitive": is_sensitive,
        "sensitive_reason": f"mot-clé détecté : {matched}" if is_sensitive else "",
    }
    return result
