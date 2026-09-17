from django.contrib import admin
from django.urls import path, include, re_path

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)

from apps.core.views import serve_frontend


class PublicSchemaAPIView(SpectacularAPIView):
    """OpenAPI schema is public metadata; no auth required."""

    permission_classes = []


class PublicSwaggerView(SpectacularSwaggerView):
    permission_classes = []


urlpatterns = [
    path("admin/", admin.site.urls),

    path(
        "api/schema/",
        PublicSchemaAPIView.as_view(),
        name="schema",
    ),

    path(
        "api/docs/",
        PublicSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),

    path(
        "api/auth/",
        include("apps.authentication.urls"),
    ),

    path(
        "api/categories/",
        include("apps.categories.urls"),
    ),
    path(
        "api/assets/",
        include("apps.assets.urls"),
    ),
    path(
        "api/income/",
        include("apps.income.urls"),
    ),
    path(
        "api/expenses/",
        include("apps.expenses.urls"),
    ),
    path(
        "api/transfers/",
        include("apps.transfers.urls"),
    ),
    path(
        "api/verification/",
        include("apps.verification.urls"),
    ),
    path(
        "api/dashboard/",
        include("apps.dashboard.urls"),
    ),
    path(
        "api/reports/",
        include("apps.reports.urls"),
    ),
    path(
        "api/analytics/",
        include("apps.analytics.urls"),
    ),
    path(
        "api/audit/",
        include("apps.audit.urls"),
    ),

    # SPA: serve the built frontend at the dev server root. Kept last so
    # every /api/ and /admin/ route above takes precedence.
    path("", serve_frontend, name="index"),
    re_path(
        r"^(?!/api/|/admin/)(?P<path>.*)$",
        serve_frontend,
        name="spa-fallback",
    ),
]