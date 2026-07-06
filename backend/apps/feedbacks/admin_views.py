import django_filters
from django.db.models import Q
from django.http import FileResponse, Http404
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response as DRFResponse

from apps.accounts.models import User
from apps.core.enums import ActionType, Role
from apps.core.permissions import IsCaseStaff

from . import workflow
from .admin_serializers import (
    AssignInputSerializer,
    CaseActionSerializer,
    CloseInputSerializer,
    FeedbackDetailSerializer,
    FeedbackListSerializer,
    PatchFeedbackSerializer,
    ReferInputSerializer,
    ReopenInputSerializer,
    RespondInputSerializer,
    TransitionInputSerializer,
)
from .models import CaseAction, Feedback


class FeedbackFilter(django_filters.FilterSet):
    date_from = django_filters.IsoDateTimeFilter(field_name="received_at", lookup_expr="gte")
    date_to = django_filters.IsoDateTimeFilter(field_name="received_at", lookup_expr="lte")

    class Meta:
        model = Feedback
        fields = ["status", "feedback_type", "priority", "program", "assigned_to"]


class FeedbackAdminViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """
    Gestion des feedbacks NON sensibles (les cas sensibles sont isolés dans le
    module PSEA et exclus ici par construction du queryset).

    Pas de création/suppression : les feedbacks naissent de la collecte (Sprint 1)
    et ne sont jamais supprimés (audit). Seuls GET/PATCH + actions de workflow.
    """

    permission_classes = [IsCaseStaff]
    filterset_class = FeedbackFilter
    search_fields = ["tracking_code", "message"]
    ordering_fields = ["received_at", "due_at", "priority", "status"]
    ordering = ["-received_at"]
    http_method_names = ["get", "patch", "head", "options", "post"]

    def perform_update(self, serializer):
        """PATCH (re)classification : on journalise la modification."""
        instance = serializer.save()
        CaseAction.objects.create(
            feedback=instance,
            actor=self.request.user,
            action_type=ActionType.CLASSIFICATION,
            description="Classification modifiée manuellement.",
        )

    def get_serializer_class(self):
        if self.action == "list":
            return FeedbackListSerializer
        if self.action == "partial_update":
            return PatchFeedbackSerializer
        return FeedbackDetailSerializer

    def get_queryset(self):
        user = self.request.user
        qs = (
            Feedback.objects.filter(
                organization=user.organization, is_sensitive=False
            )
            .select_related("program", "location", "assigned_to", "created_by")
        )
        if self.action in ("retrieve",):
            qs = qs.prefetch_related(
                "actions", "actions__actor", "referrals", "referrals__referred_by",
                "attachments",
            )
        # Un GESTIONNAIRE ne voit que ses cas assignés ou les cas non assignés.
        if user.role == Role.GESTIONNAIRE:
            qs = qs.filter(Q(assigned_to=user) | Q(assigned_to__isnull=True))
        return qs

    # --- Actions de workflow --------------------------------------------
    def _require_supervisor(self):
        if self.request.user.role not in (Role.SUPERVISEUR, Role.ADMIN):
            raise PermissionDenied("Réservé au superviseur ou à l'administrateur.")

    @extend_schema(request=TransitionInputSerializer, responses=FeedbackDetailSerializer)
    @action(detail=True, methods=["post"])
    def transition(self, request, pk=None):
        feedback = self.get_object()
        s = TransitionInputSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        workflow.change_status(
            feedback, s.validated_data["status"], request.user,
            note=s.validated_data.get("note", ""),
        )
        return DRFResponse(FeedbackDetailSerializer(feedback, context={"request": request}).data)

    @extend_schema(request=AssignInputSerializer, responses=FeedbackDetailSerializer)
    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        self._require_supervisor()
        feedback = self.get_object()
        s = AssignInputSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        try:
            assignee = User.objects.get(
                id=s.validated_data["user_id"],
                organization=request.user.organization,
                is_active=True,
            )
        except User.DoesNotExist:
            raise ValidationError({"user_id": "Utilisateur inconnu."})
        if assignee.role not in (Role.GESTIONNAIRE, Role.SUPERVISEUR, Role.ADMIN):
            raise ValidationError({"user_id": "Ce rôle ne peut pas être assigné à un cas."})
        workflow.assign(feedback, assignee, request.user)
        return DRFResponse(FeedbackDetailSerializer(feedback, context={"request": request}).data)

    @extend_schema(request=RespondInputSerializer, responses=FeedbackDetailSerializer)
    @action(detail=True, methods=["post"])
    def respond(self, request, pk=None):
        feedback = self.get_object()
        s = RespondInputSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        workflow.add_response(feedback, s.validated_data["content"], request.user)
        return DRFResponse(FeedbackDetailSerializer(feedback, context={"request": request}).data)

    @extend_schema(request=CloseInputSerializer, responses=FeedbackDetailSerializer)
    @action(detail=True, methods=["post"])
    def close(self, request, pk=None):
        feedback = self.get_object()
        s = CloseInputSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        workflow.close_case(feedback, s.validated_data["response_content"], request.user)
        return DRFResponse(FeedbackDetailSerializer(feedback, context={"request": request}).data)

    @extend_schema(request=ReferInputSerializer, responses=FeedbackDetailSerializer)
    @action(detail=True, methods=["post"])
    def refer(self, request, pk=None):
        feedback = self.get_object()
        s = ReferInputSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        workflow.add_referral(
            feedback,
            service_name=s.validated_data["service_name"],
            contact=s.validated_data.get("contact", ""),
            notes=s.validated_data.get("notes", ""),
            consent_documented=s.validated_data.get("consent_documented", False),
            actor=request.user,
        )
        return DRFResponse(FeedbackDetailSerializer(feedback, context={"request": request}).data)

    @extend_schema(request=ReopenInputSerializer, responses=FeedbackDetailSerializer)
    @action(detail=True, methods=["post"])
    def reopen(self, request, pk=None):
        self._require_supervisor()
        feedback = self.get_object()
        s = ReopenInputSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        workflow.reopen_case(feedback, request.user, note=s.validated_data.get("note", ""))
        return DRFResponse(FeedbackDetailSerializer(feedback, context={"request": request}).data)

    @extend_schema(responses=CaseActionSerializer(many=True))
    @action(detail=True, methods=["get"], url_path="actions")
    def history(self, request, pk=None):
        feedback = self.get_object()
        qs = feedback.actions.select_related("actor").all()
        return DRFResponse(CaseActionSerializer(qs, many=True).data)

    @extend_schema(summary="Télécharger une pièce jointe (accès contrôlé)")
    @action(detail=True, methods=["get"], url_path=r"attachments/(?P<att_id>[^/.]+)/download")
    def download_attachment(self, request, pk=None, att_id=None):
        # get_object applique le cloisonnement org + l'exclusion des cas sensibles :
        # un rôle non-PSEA ne peut donc pas télécharger une pièce d'un cas sensible.
        feedback = self.get_object()
        try:
            att = feedback.attachments.get(id=att_id)
        except feedback.attachments.model.DoesNotExist:
            raise Http404
        return FileResponse(att.file.open("rb"), as_attachment=True, filename=att.filename)

    @extend_schema(responses=dict)
    @action(detail=False, methods=["get"])
    def assignees(self, request):
        """Personnel pouvant se voir assigner un cas (pour le menu d'assignation)."""
        users = User.objects.filter(
            organization=request.user.organization,
            is_active=True,
            role__in=[Role.GESTIONNAIRE, Role.SUPERVISEUR, Role.ADMIN],
        ).values("id", "username", "role")
        return DRFResponse(list(users))
