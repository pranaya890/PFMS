from django_filters import rest_framework as filters
from rest_framework import viewsets

from apps.core.mixins import OwnerViewSetMixin

from .models import AuditLog
from .serializers import AuditLogSerializer


class AuditLogFilter(filters.FilterSet):
    class Meta:
        model = AuditLog
        fields = {
            "action": ["exact"],
            "model_name": ["exact"],
            "created_at": ["gte", "lte"],
        }


class AuditLogViewSet(
    OwnerViewSetMixin, viewsets.ReadOnlyModelViewSet
):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    filterset_class = AuditLogFilter
    search_fields = ("summary", "model_name")
    ordering_fields = ("created_at", "action")

    def get_queryset(self):
        return AuditLog.objects.filter(user=self.request.user)