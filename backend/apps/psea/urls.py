from rest_framework.routers import SimpleRouter

from .views import PSEAFeedbackViewSet

# Module PSEA isolé : /api/v1/feedbacks/psea/ (IsPSEAOrAdmin + queryset sensible).
router = SimpleRouter()
router.register(r"feedbacks/psea", PSEAFeedbackViewSet, basename="psea-feedback")

urlpatterns = router.urls
