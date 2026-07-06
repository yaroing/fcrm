"""
Exports CSV / PDF.

RÈGLE : les exports standards EXCLUENT les cas sensibles (is_sensitive=True).
Les données personnelles ne sont incluses (CSV) que pour l'ADMIN, sur demande
explicite (`?include_personal=true`).
"""
import csv

from django.http import HttpResponse, StreamingHttpResponse
from drf_spectacular.utils import extend_schema
from rest_framework.views import APIView


class _Echo:
    """Buffer factice : `write` renvoie la valeur au lieu de la stocker
    (permet de générer le CSV en flux, sans tout charger en mémoire)."""

    def write(self, value):
        return value

from apps.core.enums import Role, Status
from apps.core.permissions import IsSupervisorOrAdmin
from apps.dashboard import services as dashboard_services
from apps.feedbacks.models import Feedback


def _export_queryset(organization):
    return (
        Feedback.objects.filter(organization=organization, is_sensitive=False)
        .select_related("program", "location", "assigned_to", "submitter")
        .order_by("-received_at")
    )


class FeedbackCSVExportView(APIView):
    permission_classes = [IsSupervisorOrAdmin]

    @extend_schema(summary="Export CSV des feedbacks (hors cas sensibles)")
    def get(self, request):
        include_personal = (
            request.query_params.get("include_personal") in ("1", "true", "True")
            and request.user.role == Role.ADMIN
        )
        header = [
            "tracking_code", "received_at", "channel", "feedback_type", "status",
            "priority", "program", "location", "assigned_to", "due_at", "closed_at",
            "message",
        ]
        if include_personal:
            header += ["is_anonymous", "name", "phone", "email", "consent_given"]

        writer = csv.writer(_Echo())
        qs = _export_queryset(request.user.organization)

        def rows():
            yield writer.writerow(header)
            for f in qs.iterator():
                row = [
                    f.tracking_code, f.received_at.isoformat(), f.channel, f.feedback_type,
                    f.status, f.priority,
                    f.program.name if f.program else "",
                    f.location.name if f.location else "",
                    f.assigned_to.username if f.assigned_to else "",
                    f.due_at.isoformat() if f.due_at else "",
                    f.closed_at.isoformat() if f.closed_at else "",
                    f.message.replace("\n", " "),
                ]
                if include_personal:
                    sub = getattr(f, "submitter", None)
                    row += [
                        sub.is_anonymous if sub else "",
                        (sub.name or "") if sub else "",
                        (sub.phone or "") if sub else "",
                        (sub.email or "") if sub else "",
                        sub.consent_given if sub else "",
                    ]
                yield writer.writerow(row)

        response = StreamingHttpResponse(rows(), content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="feedbacks.csv"'
        return response


class FeedbackPDFExportView(APIView):
    permission_classes = [IsSupervisorOrAdmin]

    @extend_schema(summary="Rapport PDF synthétique (KPI)")
    def get(self, request):
        # Import local : ReportLab n'est nécessaire que pour cette vue.
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import cm
        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            Spacer,
            Table,
            TableStyle,
        )

        org = request.user.organization
        kpi = dashboard_services.summary(org, request.user)
        by_program = dashboard_services.by_program(org)

        response = HttpResponse(content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="rapport_fcrm.pdf"'

        doc = SimpleDocTemplate(response, pagesize=A4, title="Rapport FCRM")
        styles = getSampleStyleSheet()
        story = [
            Paragraph(f"Rapport FCRM — {org.name}", styles["Title"]),
            Spacer(1, 0.5 * cm),
            Paragraph("Indicateurs clés", styles["Heading2"]),
        ]

        kpi_rows = [
            ["Total feedbacks", kpi["total"]],
            ["Taux de clôture", f"{kpi['closure_rate']} %"],
            ["Clôture avec réponse", f"{kpi['closure_with_response_rate']} %"],
            ["Respect du SLA", f"{kpi['sla_compliance_rate']} %"],
            ["Cas en retard", kpi["overdue_count"]],
            ["Délai moyen (h)", kpi["avg_resolution_hours"]],
        ]
        t = Table(kpi_rows, colWidths=[8 * cm, 4 * cm])
        t.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("BACKGROUND", (0, 0), (0, -1), colors.whitesmoke),
        ]))
        story += [t, Spacer(1, 0.5 * cm), Paragraph("Par programme", styles["Heading2"])]

        prog_rows = [["Programme", "Volume", "Clôture %", "Délai moy. (h)"]]
        for p in by_program:
            prog_rows.append([p["name"], p["count"], f"{p['closure_rate']}", p["avg_hours"]])
        if len(prog_rows) == 1:
            prog_rows.append(["—", 0, 0, 0])
        pt = Table(prog_rows, colWidths=[7 * cm, 3 * cm, 3 * cm, 3 * cm])
        pt.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ]))
        story.append(pt)
        story += [
            Spacer(1, 0.5 * cm),
            Paragraph(
                "Rapport généré automatiquement — cas sensibles exclus.",
                styles["Italic"],
            ),
        ]
        doc.build(story)
        return response
