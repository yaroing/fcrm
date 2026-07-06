from rest_framework.routers import SimpleRouter

from .admin_views import UserAdminViewSet

# Sprint 3 — administration des utilisateurs (ADMIN). Monté à la racine /api/v1/.
router = SimpleRouter()
router.register(r"admin/users", UserAdminViewSet, basename="admin-user")

urlpatterns = router.urls
