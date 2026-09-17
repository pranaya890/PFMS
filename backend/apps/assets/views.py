from rest_framework import viewsets

from apps.core.mixins import OwnerViewSetMixin

from .filters import AssetFilter
from .models import Asset
from .serializers import AssetSerializer


class AssetViewSet(OwnerViewSetMixin, viewsets.ModelViewSet):
    queryset = Asset.objects.all()
    serializer_class = AssetSerializer
    filterset_class = AssetFilter
    search_fields = ("name", "notes")
    ordering_fields = ("name", "balance", "created_at")