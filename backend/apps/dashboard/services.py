"""
Calcul des indicateurs (KPI) du tableau de bord.

Tous les calculs sont cloisonnés par organisation et EXCLUENT les cas sensibles
(is_sensitive=False), sauf le compteur dédié `sensitive_count` réservé à l'ADMIN.
"""
from datetime import timedelta

from django.db.models import (
    Avg,
    Count,
    DurationField,
    ExpressionWrapper,
    F,
    Q,
)
from django.utils import timezone

from apps.core.enums import Role, Status
from apps.feedbacks.models import Feedback

PERIOD_DAYS = {"week": 7, "month": 30, "quarter": 90}


def _base_qs(organization, program_id=None):
    qs = Feedback.objects.filter(organization=organization, is_sensitive=False)
    if program_id:
        qs = qs.filter(program_id=program_id)
    return qs


def _apply_period(qs, period):
    days = PERIOD_DAYS.get(period)
    if days:
        qs = qs.filter(received_at__gte=timezone.now() - timedelta(days=days))
    return qs


def _avg_resolution_hours(qs):
    closed = qs.filter(status=Status.CLOTURE, closed_at__isnull=False)
    agg = closed.annotate(
        duration=ExpressionWrapper(
            F("closed_at") - F("received_at"), output_field=DurationField()
        )
    ).aggregate(avg=Avg("duration"))
    avg = agg["avg"]
    return round(avg.total_seconds() / 3600, 1) if avg else 0.0


def summary(organization, user, period=None, program_id=None):
    now = timezone.now()
    qs = _apply_period(_base_qs(organization, program_id), period)

    total = qs.count()
    closed = qs.filter(status=Status.CLOTURE)
    closed_count = closed.count()
    closed_with_response = closed.filter(response__isnull=False).count()

    overdue = qs.exclude(status=Status.CLOTURE).filter(
        due_at__isnull=False, due_at__lt=now
    ).count()

    # Respect du SLA : clôturé avant échéance OU encore ouvert et dans les délais.
    in_sla = qs.filter(
        Q(status=Status.CLOTURE, closed_at__lte=F("due_at"))
        | Q(~Q(status=Status.CLOTURE), due_at__gte=now)
        | Q(due_at__isnull=True)
    ).count()

    def rate(n, d):
        return round(100 * n / d, 1) if d else 0.0

    data = {
        "total": total,
        "closed": closed_count,
        "closure_rate": rate(closed_count, total),
        "closure_with_response_rate": rate(closed_with_response, total),
        "overdue_count": overdue,
        "sla_compliance_rate": rate(in_sla, total),
        "avg_resolution_hours": _avg_resolution_hours(qs),
        "by_type": by_type(organization, period, program_id),
        "by_channel": _group(qs, "channel"),
        "by_status": _group(qs, "status"),
    }
    # Le nombre de cas sensibles n'est visible que par l'ADMIN.
    if user.role == Role.ADMIN:
        data["sensitive_count"] = Feedback.objects.filter(
            organization=organization, is_sensitive=True
        ).count()
    return data


def _group(qs, field):
    return {
        row[field]: row["count"]
        for row in qs.values(field).annotate(count=Count("id")).order_by()
    }


def by_type(organization, period=None, program_id=None):
    qs = _apply_period(_base_qs(organization, program_id), period)
    return _group(qs, "feedback_type")


def by_program(organization):
    qs = _base_qs(organization)
    rows = []
    for r in (
        qs.values("program__id", "program__name")
        .annotate(count=Count("id"))
        .order_by("-count")
    ):
        prog_qs = qs.filter(program__id=r["program__id"])
        closed = prog_qs.filter(status=Status.CLOTURE).count()
        rows.append({
            "program_id": r["program__id"],
            "name": r["program__name"] or "—",
            "count": r["count"],
            "closure_rate": round(100 * closed / r["count"], 1) if r["count"] else 0.0,
            "avg_hours": _avg_resolution_hours(prog_qs),
        })
    return rows


def trends(organization, program_id=None, weeks=8):
    """Volume hebdomadaire sur les `weeks` dernières semaines."""
    qs = _base_qs(organization, program_id)
    now = timezone.now()
    buckets = []
    for i in range(weeks - 1, -1, -1):
        start = now - timedelta(days=7 * (i + 1))
        end = now - timedelta(days=7 * i)
        week_qs = qs.filter(received_at__gte=start, received_at__lt=end)
        buckets.append({
            "week_start": start.date().isoformat(),
            "count": week_qs.count(),
            "by_type": _group(week_qs, "feedback_type"),
        })
    return buckets


def sla_report(organization, program_id=None):
    now = timezone.now()
    qs = _base_qs(organization, program_id)
    total = qs.count()
    overdue = qs.exclude(status=Status.CLOTURE).filter(
        due_at__isnull=False, due_at__lt=now
    ).count()
    return {
        "total": total,
        "overdue_count": overdue,
        "avg_resolution_hours": _avg_resolution_hours(qs),
        "by_status": _group(qs, "status"),
    }
