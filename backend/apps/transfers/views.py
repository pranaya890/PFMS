from django.db import transaction
from rest_framework import viewsets

from apps.assets.models import Asset
from apps.core.mixins import OwnerViewSetMixin
from apps.core.utils import set_asset_balance

from .models import Transfer
from .serializers import TransferSerializer


class TransferViewSet(OwnerViewSetMixin, viewsets.ModelViewSet):
    queryset = Transfer.objects.all()
    serializer_class = TransferSerializer
    search_fields = ("note",)
    ordering_fields = ("date", "amount", "created_at")

    def perform_destroy(self, instance):
        with transaction.atomic():
            src = Asset.objects.select_for_update().get(pk=instance.from_asset_id)
            dst = Asset.objects.select_for_update().get(pk=instance.to_asset_id)

            set_asset_balance(src, src.balance + instance.amount)
            set_asset_balance(dst, dst.balance - (instance.amount - instance.fee))

            instance.delete()