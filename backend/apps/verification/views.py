from rest_framework import viewsets

from apps.core.mixins import OwnerViewSetMixin

from .models import Reconciliation
from .serializers import ReconciliationSerializer


class ReconciliationViewSet(OwnerViewSetMixin, viewsets.ModelViewSet):
    queryset = Reconciliation.objects.all()
    serializer_class = ReconciliationSerializer
    ordering_fields = ("created_at", "status")

    def perform_destroy(self, instance):
        instance.delete()