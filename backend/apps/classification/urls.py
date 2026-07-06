from rest_framework.routers import SimpleRouter

from .views import KeywordViewSet

# Sprint 3 — administration des mots-clés sensibles / de classification (ADMIN).
router = SimpleRouter()
router.register(r"admin/sensitive-keywords", KeywordViewSet, basename="admin-keyword")

urlpatterns = router.urls
