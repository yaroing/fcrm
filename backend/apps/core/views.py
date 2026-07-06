from django.db import connection
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    """Vérifie que l'API et la base de données répondent."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(summary="Santé du service", responses={200: dict})
    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            db_ok = True
        except Exception:
            db_ok = False
        return Response({"status": "ok", "database": db_ok})
