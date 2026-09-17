from django.urls import include, path

from rest_framework.routers import DefaultRouter

from .views import ReconciliationViewSet

router = DefaultRouter()
router.register("", ReconciliationViewSet, basename="reconciliations")

urlpatterns = [
    path("", include(router.urls)),
]