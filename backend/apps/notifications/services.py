"""
Création + envoi (simulé) de notifications.

En V1 (NOTIFICATIONS_MODE=SIMULATED), l'envoi est exécuté immédiatement et
enregistré avec le statut SIMULATED — sans dépendance à un broker. Pour passer
en asynchrone réel, remplacer l'appel direct par `send_notification.delay(...)`.

RÈGLE PSEA : ne jamais passer le contenu d'une plainte sensible dans `content`.
"""
from .models import Notification
from .tasks import send_notification


def create_notification(*, recipient, channel, content, feedback=None) -> Notification:
    notif = Notification.objects.create(
        feedback=feedback,
        recipient=recipient,
        channel=channel,
        content=content,
    )
    # Envoi synchrone en mode simulé (pas de broker requis pour les tests).
    send_notification(notif.id)
    notif.refresh_from_db()
    return notif
