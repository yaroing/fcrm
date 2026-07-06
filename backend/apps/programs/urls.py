from django.urls import path
from rest_framework.routers import SimpleRouter

from .admin_views import (
    LocationViewSet,
    ProgramViewSet,
    ResponseTemplateViewSet,
    SLAConfigViewSet,
)
from .views import (
    PublicLocationListView,
    PublicProgramListView,
    ResponseTemplateListView,
)

router = SimpleRouter()
router.register(r"admin/programs", ProgramViewSet, basename="admin-program")
router.register(r"admin/locations", LocationViewSet, basename="admin-location")
router.register(r"admin/sla", SLAConfigViewSet, basename="admin-sla")
router.register(r"admin/response-templates", ResponseTemplateViewSet, basename="admin-template")

# Sprint 1 : endpoints publics. Sprint 3 : administration de la configuration.
urlpatterns = [
    path("public/programs/", PublicProgramListView.as_view(), name="public-programs"),
    path("public/locations/", PublicLocationListView.as_view(), name="public-locations"),
    path("response-templates/", ResponseTemplateListView.as_view(), name="response-templates"),
] + router.urls
