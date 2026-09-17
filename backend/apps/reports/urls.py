from django.urls import path

from .views import LedgerExportView, MonthlySummaryView

urlpatterns = [
    path(
        "monthly-summary/",
        MonthlySummaryView.as_view(),
        name="report-monthly-summary",
    ),
    path(
        "export/",
        LedgerExportView.as_view(),
        name="report-export",
    ),
]