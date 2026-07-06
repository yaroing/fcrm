"""
Charge un jeu de données de démonstration cohérent (idempotent).

À NE PAS exécuter en production : crée des comptes avec mots de passe connus.
Lancement : python manage.py seed_demo
"""
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import Organization, User
from apps.classification.models import Keyword
from apps.core.enums import (
    Channel,
    FeedbackType,
    Language,
    LocationLevel,
    Priority,
    Role,
    Status,
)
from apps.feedbacks.models import CaseAction, Feedback, Submitter
from apps.feedbacks.utils import generate_tracking_code
from apps.programs.models import Location, Program, ResponseTemplate, SLAConfig

# Mots-clés sensibles & de classification par défaut (extrait du §3.6).
SENSITIVE_KEYWORDS = {
    Language.FR: ["viol", "abus", "agression", "harcelement", "corruption", "exploitation"],
    Language.EN: ["rape", "abuse", "assault", "harassment", "bribe", "corruption"],
    Language.HA: ["cin zarafin", "cin hanci"],
}
TYPE_KEYWORDS = {
    Language.FR: {
        FeedbackType.PLAINTE: ["manque", "pas recu", "incomplet", "probleme", "injuste"],
        FeedbackType.QUESTION: ["quand", "comment", "ou", "pourquoi", "eligible"],
        FeedbackType.SUGGESTION: ["proposer", "idee", "ameliorer", "devrait"],
        FeedbackType.APPRECIATION: ["merci", "bravo", "satisfait", "felicitations"],
    },
    Language.EN: {
        FeedbackType.PLAINTE: ["missing", "didnt receive", "incomplete", "problem", "unfair"],
        FeedbackType.QUESTION: ["when", "how", "where", "why", "eligible"],
        FeedbackType.SUGGESTION: ["suggest", "idea", "improve", "should"],
        FeedbackType.APPRECIATION: ["thanks", "great", "satisfied", "congratulations"],
    },
}

DEMO_USERS = [
    ("superviseur", Role.SUPERVISEUR),
    ("gestionnaire", Role.GESTIONNAIRE),
    ("agent", Role.AGENT_TERRAIN),
    ("psea", Role.PSEA_FOCAL_POINT),
]


class Command(BaseCommand):
    help = "Charge les données de démonstration (organisation, users, config, feedbacks)."

    @transaction.atomic
    def handle(self, *args, **options):
        org = self._seed_organization()
        self._seed_users(org)
        programs = self._seed_programs(org)
        self._seed_locations(org)
        self._seed_sla(org)
        self._seed_keywords(org)
        self._seed_templates(org)
        self._seed_feedbacks(org, programs)
        self.stdout.write(self.style.SUCCESS("✔ Données de démonstration chargées."))
        self._print_credentials()

    # ------------------------------------------------------------------ #
    def _seed_organization(self):
        org, created = Organization.objects.get_or_create(
            slug=settings.DEFAULT_ORG_SLUG,
            defaults={"name": settings.DEFAULT_ORG_NAME},
        )
        self._log("Organisation", org.name, created)
        return org

    def _seed_users(self, org):
        admin, created = User.objects.get_or_create(
            username=settings.DEMO_ADMIN_USERNAME,
            defaults={
                "email": settings.DEMO_ADMIN_EMAIL,
                "role": Role.ADMIN,
                "organization": org,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin.set_password(settings.DEMO_ADMIN_PASSWORD)
            admin.save()
        self._log("Admin", admin.username, created)

        for username, role in DEMO_USERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": f"{username}@{org.slug}.org",
                    "role": role,
                    "organization": org,
                    "is_staff": False,
                },
            )
            if created:
                user.set_password(settings.DEMO_DEFAULT_PASSWORD)
                user.save()
            self._log("User", f"{username} [{role}]", created)

    def _seed_programs(self, org):
        data = [
            ("Distribution alimentaire", 72, 24),
            ("Eau & Assainissement", 72, 24),
            ("Santé", 48, 12),
        ]
        programs = []
        for name, std, urg in data:
            p, created = Program.objects.get_or_create(
                organization=org,
                name=name,
                defaults={"sla_standard_hours": std, "sla_urgent_hours": urg},
            )
            programs.append(p)
            self._log("Programme", name, created)
        return programs

    def _seed_locations(self, org):
        country, _ = Location.objects.get_or_create(
            organization=org, name="Niger", defaults={"level": LocationLevel.COUNTRY}
        )
        region, _ = Location.objects.get_or_create(
            organization=org,
            name="Zinder",
            defaults={"level": LocationLevel.REGION, "parent": country},
        )
        Location.objects.get_or_create(
            organization=org,
            name="Camp Zinder Nord",
            defaults={"level": LocationLevel.SITE, "parent": region},
        )
        self._log("Localisations", "Niger > Zinder > Camp Zinder Nord", True)

    def _seed_sla(self, org):
        for ftype in FeedbackType.values:
            SLAConfig.objects.get_or_create(
                organization=org,
                feedback_type=ftype,
                priority=Priority.NORMAL,
                defaults={"hours": 72},
            )
        # SLA PSEA recommandé : 24h (cas sensibles, priorité critique).
        SLAConfig.objects.get_or_create(
            organization=org,
            feedback_type=FeedbackType.PLAINTE,
            priority=Priority.CRITICAL,
            defaults={"hours": 24},
        )
        self._log("SLAConfig", "défauts + PSEA 24h", True)

    def _seed_keywords(self, org):
        for lang, words in SENSITIVE_KEYWORDS.items():
            for w in words:
                Keyword.objects.get_or_create(
                    organization=org, keyword=w, language=lang,
                    defaults={"is_sensitive": True},
                )
        for lang, by_type in TYPE_KEYWORDS.items():
            for ftype, words in by_type.items():
                for w in words:
                    Keyword.objects.get_or_create(
                        organization=org, keyword=w, language=lang,
                        defaults={"category": ftype, "is_sensitive": False},
                    )
        self._log("Mots-clés", "FR/EN (+ amorce Hausa)", True)

    def _seed_templates(self, org):
        ResponseTemplate.objects.get_or_create(
            organization=org,
            name="Clôture standard (FR)",
            defaults={
                "language": Language.FR,
                "content": "Bonjour, votre message a été traité. Merci de votre confiance.",
            },
        )
        ResponseTemplate.objects.get_or_create(
            organization=org,
            name="Clôture PSEA neutre (FR)",
            defaults={
                "language": Language.FR,
                "content": "Votre signalement a été reçu et traité conformément à nos procédures.",
            },
        )
        self._log("Modèles de réponse", "standard + PSEA", True)

    def _seed_feedbacks(self, org, programs):
        if Feedback.objects.filter(organization=org).exists():
            self.stdout.write("  Feedbacks démo déjà présents — on saute.")
            return

        samples = [
            {
                "type": FeedbackType.PLAINTE,
                "msg": "Lors de la distribution, je n'ai pas reçu la ration complète.",
                "sensitive": False,
            },
            {
                "type": FeedbackType.QUESTION,
                "msg": "Quand aura lieu la prochaine distribution d'eau ?",
                "sensitive": False,
            },
            {
                "type": FeedbackType.APPRECIATION,
                "msg": "Merci pour votre aide, l'équipe a été formidable.",
                "sensitive": False,
            },
            {
                "type": FeedbackType.PLAINTE,
                "msg": "[CAS SENSIBLE DEMO] Signalement d'un abus lors d'une distribution.",
                "sensitive": True,
            },
        ]
        for s in samples:
            fb = Feedback.objects.create(
                organization=org,
                tracking_code=generate_tracking_code(),
                channel=Channel.WEB,
                feedback_type=s["type"],
                program=programs[0],
                message=s["msg"],
                status=Status.RECU,
                is_sensitive=s["sensitive"],
                sensitive_reason="mot-clé: abus" if s["sensitive"] else "",
                priority=Priority.CRITICAL if s["sensitive"] else Priority.NORMAL,
            )
            Submitter.objects.create(feedback=fb, is_anonymous=True)
            CaseAction.objects.create(
                feedback=fb,
                action_type="CREATION",
                new_status=Status.RECU,
                description="Feedback créé (seed).",
            )
        self._log("Feedbacks démo", f"{len(samples)} créés (dont 1 sensible isolé)", True)

    # ------------------------------------------------------------------ #
    def _log(self, kind, label, created):
        tag = self.style.SUCCESS("créé") if created else self.style.WARNING("existant")
        self.stdout.write(f"  [{tag}] {kind}: {label}")

    def _print_credentials(self):
        self.stdout.write(self.style.HTTP_INFO("\n--- Comptes de démonstration (LOCAL UNIQUEMENT) ---"))
        self.stdout.write(f"  admin / {settings.DEMO_ADMIN_PASSWORD}   (ADMIN, superuser)")
        for username, role in DEMO_USERS:
            self.stdout.write(f"  {username} / {settings.DEMO_DEFAULT_PASSWORD}   ({role})")
        self.stdout.write("")
