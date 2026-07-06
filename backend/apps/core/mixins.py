"""
Mixins de ViewSet pour le cloisonnement multi-tenant et l'isolation PSEA.
"""


class OrganizationScopedQuerysetMixin:
    """
    Restreint automatiquement le queryset à l'organisation de l'utilisateur
    connecté, et force `organization` à la création.

    Le modèle ciblé doit posséder un champ `organization`.
    """

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_authenticated and getattr(user, "organization_id", None):
            return qs.filter(organization_id=user.organization_id)
        return qs.none()

    def perform_create(self, serializer):
        serializer.save(organization=self.request.user.organization)


class ExcludeSensitiveMixin:
    """
    Exclut par défaut les feedbacks sensibles (is_sensitive=True) de tous les
    querysets standard. SEULS les ViewSets PSEA contournent ce filtre.

    À combiner APRÈS OrganizationScopedQuerysetMixin dans l'ordre d'héritage.
    """

    def get_queryset(self):
        return super().get_queryset().filter(is_sensitive=False)
