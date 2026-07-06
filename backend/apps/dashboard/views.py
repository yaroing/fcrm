from django.core.cache import cache
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsSupervisorOrAdmin

from . import services

# Durée de mise en cache des agrégats (quasi temps réel, soulage la base).
CACHE_TTL = 60


def _cached(key, builder):
    value = cache.get(key)
    if value is None:
        value = builder()
        cache.set(key, value, CACHE_TTL)
    return value


class _BaseDashboardView(APIView):
    permission_classes = [IsSupervisorOrAdmin]

    @property
    def org(self):
        return self.request.user.organization


class SummaryView(_BaseDashboardView):
    @extend_schema(summary="KPI synthétiques du tableau de bord")
    def get(self, request):
        period = request.query_params.get("period") or "all"
        program = request.query_params.get("program_id") or "all"
        # La clé inclut le rôle (le compteur de cas sensibles dépend du rôle).
        key = f"dash:summary:{self.org.id}:{request.user.role}:{period}:{program}"
        data = _cached(key, lambda: services.summary(
            self.org, request.user,
            period=request.query_params.get("period"),
            program_id=request.query_params.get("program_id"),
        ))
        return Response(data)


class TrendsView(_BaseDashboardView):
    @extend_schema(summary="Tendance hebdomadaire")
    def get(self, request):
        program = request.query_params.get("program_id") or "all"
        key = f"dash:trends:{self.org.id}:{program}"
        data = _cached(key, lambda: services.trends(
            self.org, program_id=request.query_params.get("program_id")
        ))
        return Response(data)


class ByTypeView(_BaseDashboardView):
    @extend_schema(summary="Répartition par type")
    def get(self, request):
        return Response(
            services.by_type(self.org, program_id=request.query_params.get("program_id"))
        )


class ByProgramView(_BaseDashboardView):
    @extend_schema(summary="Volume et résolution par programme")
    def get(self, request):
        key = f"dash:byprogram:{self.org.id}"
        return Response(_cached(key, lambda: services.by_program(self.org)))


class SLAView(_BaseDashboardView):
    @extend_schema(summary="Indicateurs SLA")
    def get(self, request):
        return Response(
            services.sla_report(self.org, program_id=request.query_params.get("program_id"))
        )
