"""
Énumérations métier du FCRM.

DÉCISION D'ARCHITECTURE : les codes stockés en base sont en FRANÇAIS
(conformément au cahier des charges). Les libellés affichés à l'utilisateur
sont traduits côté frontend via i18n (FR/EN/Hausa) — les `label` ci-dessous
ne servent qu'à l'admin Django.
"""
from django.db import models


class Role(models.TextChoices):
    ADMIN = "ADMIN", "Administrateur"
    SUPERVISEUR = "SUPERVISEUR", "Superviseur"
    GESTIONNAIRE = "GESTIONNAIRE", "Gestionnaire de cas"
    AGENT_TERRAIN = "AGENT_TERRAIN", "Agent terrain"
    PSEA_FOCAL_POINT = "PSEA_FOCAL_POINT", "Point focal PSEA"


class Channel(models.TextChoices):
    WEB = "WEB", "Formulaire web"
    SMS = "SMS", "SMS"
    AGENT = "AGENT", "Saisie agent terrain"
    MESSAGING_SIMULATED = "MESSAGING_SIMULATED", "Messagerie (simulée)"


class FeedbackType(models.TextChoices):
    PLAINTE = "PLAINTE", "Plainte"
    QUESTION = "QUESTION", "Question"
    SUGGESTION = "SUGGESTION", "Suggestion"
    APPRECIATION = "APPRECIATION", "Appréciation"


class Status(models.TextChoices):
    RECU = "RECU", "Reçu"
    EN_ANALYSE = "EN_ANALYSE", "En analyse"
    ASSIGNE = "ASSIGNE", "Assigné"
    TRAITE = "TRAITE", "Traité"
    CLOTURE = "CLOTURE", "Clôturé"
    ROUVERT = "ROUVERT", "Rouvert"


class Priority(models.TextChoices):
    LOW = "LOW", "Faible"
    NORMAL = "NORMAL", "Normale"
    HIGH = "HIGH", "Élevée"
    CRITICAL = "CRITICAL", "Critique"


class ActionType(models.TextChoices):
    CREATION = "CREATION", "Création"
    STATUS_CHANGE = "STATUS_CHANGE", "Changement de statut"
    ASSIGNMENT = "ASSIGNMENT", "Assignation"
    COMMENT = "COMMENT", "Commentaire interne"
    CLASSIFICATION = "CLASSIFICATION", "Classification"
    RESPONSE = "RESPONSE", "Réponse"
    REFERENCE = "REFERENCE", "Référencement"
    REOPEN = "REOPEN", "Réouverture"
    PSEA_CONFIRM = "PSEA_CONFIRM", "Confirmation cas sensible"
    PSEA_RECLASSIFY = "PSEA_RECLASSIFY", "Reclassement (faux positif)"


class SentVia(models.TextChoices):
    EMAIL = "EMAIL", "Email"
    SMS = "SMS", "SMS"
    DISPLAY = "DISPLAY", "Affichage écran"


class DeliveryStatus(models.TextChoices):
    PENDING = "PENDING", "En attente"
    SENT = "SENT", "Envoyé"
    FAILED = "FAILED", "Échec"
    SIMULATED = "SIMULATED", "Simulé"


class LocationLevel(models.TextChoices):
    COUNTRY = "COUNTRY", "Pays"
    REGION = "REGION", "Région"
    DISTRICT = "DISTRICT", "District / Commune"
    SITE = "SITE", "Site / Camp"


class Language(models.TextChoices):
    FR = "fr", "Français"
    EN = "en", "English"
    HA = "ha", "Hausa"
