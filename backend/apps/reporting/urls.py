from django.urls import path

from .views import FeedbackCSVExportView, FeedbackPDFExportView

# Sprint 3 — exports (SUPERVISEUR / ADMIN). Les cas sensibles sont exclus.
urlpatterns = [
    path("exports/feedbacks.csv", FeedbackCSVExportView.as_view(), name="export-csv"),
    path("exports/feedbacks.pdf", FeedbackPDFExportView.as_view(), name="export-pdf"),
]
