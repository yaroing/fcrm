from django.urls import path

from .views import ByProgramView, ByTypeView, SLAView, SummaryView, TrendsView

# Sprint 3 — KPI (SUPERVISEUR / ADMIN).
urlpatterns = [
    path("dashboard/summary/", SummaryView.as_view(), name="dashboard-summary"),
    path("dashboard/trends/", TrendsView.as_view(), name="dashboard-trends"),
    path("dashboard/by-type/", ByTypeView.as_view(), name="dashboard-by-type"),
    path("dashboard/by-program/", ByProgramView.as_view(), name="dashboard-by-program"),
    path("dashboard/sla/", SLAView.as_view(), name="dashboard-sla"),
]
