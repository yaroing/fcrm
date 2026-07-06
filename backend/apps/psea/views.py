"""
Module PSEA — accès isolé aux cas sensibles.

Sécurité (double barrière) :
  - permission IsPSEAOrAdmin (lecture) / IsPSEAFocal (traitement) ;
  - queryset restreint à is_sensitive=True ET à l'organisation de l'utilisateur.

L'ADMIN dispose d'un accès en LECTURE SEULE (auditabilité) ; il ne peut pas
confirmer, reclasser ni clôturer (réservé au point focal PSEA).
"""
import logging

from django.http import FileResponse, Http404
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from apps.core.enums import ActionType, Role, Status
from apps.core.permissions import IsPSEAOrAdmin
from apps.feedbacks import workflow
from apps.feedbacks.admin_serializers import (
    FeedbackDetailSerializer,
    FeedbackListSerializer,
)
from apps.feedbacks.models import CaseAction, Feedback

from .serializers import (
    PSEACloseInputSerializer,
    PSEANoteInputSerializer,
    PSEAReclassifyInputSerializer,
)

audit = logging.getLogger("fcrm.audit")


class PSEAFeedbackViewSet(
    mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    """Liste et traitement des feedbacks sensibles (isolés du flux standard)."""

    permission_classes = [IsPSEAOrAdmin]
    ordering = ["-received_at"]

    def get_serializer_class(self):
        return FeedbackListSerializer if self.action == "list" else FeedbackDetailSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Feedback.objects.filter(
            organization=user.organization, is_sensitive=True
        ).select_related("program", "location", "assigned_to")
        if self.action == "retrieve":
            qs = qs.prefetch_related("actions", "actions__actor", "attachments")
        return qs

    @extend_schema(summary="Télécharger une pièce jointe d'un cas sensible")
    @action(detail=True, methods=["get"], url_path=r"attachments/(?P<att_id>[^/.]+)/download")
    def download_attachment(self, request, pk=None, att_id=None):
        feedback = self.get_object()  # queryset is_sensitive=True + org
        try:
            att = feedback.attachments.get(id=att_id)
        except feedback.attachments.model.DoesNotExist:
            raise Http404
        return FileResponse(att.file.open("rb"), as_attachment=True, filename=att.filename)

    def _require_focal(self):
        """Bloque les mutations pour l'ADMIN (accès audit en lecture seule)."""
        if self.request.user.role != Role.PSEA_FOCAL_POINT:
            raise PermissionDenied(
                "Action réservée au point focal PSEA (l'admin a un accès en lecture)."
            )

    @extend_schema(responses=FeedbackDetailSerializer)
    @action(detail=True, methods=["post"])
    def confirm(self, request, pk=None):
        """Confirme un vrai cas sensible et le met en analyse."""
        self._require_focal()
        feedback = self.get_object()
        CaseAction.objects.create(
            feedback=feedback, actor=request.user,
            action_type=ActionType.PSEA_CONFIRM,
            description="Cas sensible confirmé.",
        )
        if feedback.status == Status.RECU:
            workflow.change_status(feedback, Status.EN_ANALYSE, request.user,
                                   note="Prise en charge PSEA.")
        audit.info("PSEA confirm by %s on %s", request.user.username, feedback.tracking_code)
        return Response(FeedbackDetailSerializer(feedback, context={"request": request}).data)

    @extend_schema(request=PSEAReclassifyInputSerializer, responses=FeedbackDetailSerializer)
    @action(detail=True, methods=["post"])
    def reclassify(self, request, pk=None):
        """Faux positif : bascule le cas vers le flux standard (non sensible)."""
        self._require_focal()
        feedback = self.get_object()
        s = PSEAReclassifyInputSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        feedback.is_sensitive = False
        feedback.sensitive_reason = ""
        feedback.save(update_fields=["is_sensitive", "sensitive_reason", "updated_at"])
        CaseAction.objects.create(
            feedback=feedback, actor=request.user,
            action_type=ActionType.PSEA_RECLASSIFY,
            description="Reclassé vers le flux standard (faux positif). "
                        + s.validated_data.get("reason", ""),
        )
        audit.info("PSEA reclassify by %s on %s", request.user.username, feedback.tracking_code)
        return Response(FeedbackDetailSerializer(feedback, context={"request": request}).data)

    @extend_schema(request=PSEANoteInputSerializer, responses=FeedbackDetailSerializer)
    @action(detail=True, methods=["post"], url_path="note")
    def add_note(self, request, pk=None):
        """Note interne confidentielle (visible PSEA + admin uniquement)."""
        self._require_focal()
        feedback = self.get_object()
        s = PSEANoteInputSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        CaseAction.objects.create(
            feedback=feedback, actor=request.user,
            action_type=ActionType.COMMENT,
            description=s.validated_data["note"],
        )
        return Response(FeedbackDetailSerializer(feedback, context={"request": request}).data)

    @extend_schema(request=PSEACloseInputSerializer, responses=FeedbackDetailSerializer)
    @action(detail=True, methods=["post"])
    def close(self, request, pk=None):
        """Clôture sécurisée : message neutre imposé, jamais de détail du traitement."""
        self._require_focal()
        feedback = self.get_object()
        s = PSEACloseInputSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        if s.validated_data.get("note"):
            CaseAction.objects.create(
                feedback=feedback, actor=request.user,
                action_type=ActionType.COMMENT,
                description=s.validated_data["note"],
            )
        workflow.close_case(feedback, "", request.user, neutral=True, force=True)
        audit.info("PSEA close by %s on %s", request.user.username, feedback.tracking_code)
        return Response(FeedbackDetailSerializer(feedback, context={"request": request}).data)
