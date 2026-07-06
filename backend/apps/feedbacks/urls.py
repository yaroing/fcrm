from django.urls import path
from rest_framework.routers import SimpleRouter

from .admin_views import FeedbackAdminViewSet
from .views import (
    AgentFeedbackSubmitView,
    FeedbackTrackView,
    PublicFeedbackSubmitView,
)

router = SimpleRouter()
router.register(r"admin/feedbacks", FeedbackAdminViewSet, basename="admin-feedback")

# Sprint 1 (collecte publique) + Sprint 2 (administration des cas non sensibles).
urlpatterns = [
    path("feedbacks/", PublicFeedbackSubmitView.as_view(), name="feedback-submit"),
    path("feedbacks/agent/", AgentFeedbackSubmitView.as_view(), name="feedback-agent"),
    path(
        "feedbacks/track/<str:tracking_code>/",
        FeedbackTrackView.as_view(),
        name="feedback-track",
    ),
] + router.urls
