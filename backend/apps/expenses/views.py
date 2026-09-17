from django.db import transaction
from rest_framework import viewsets

from apps.assets.models import Asset
from apps.core.mixins import OwnerViewSetMixin

from .models import Expense
from .serializers import ExpenseSerializer


class ExpenseViewSet(OwnerViewSetMixin, viewsets.ModelViewSet):
    queryset = Expense.objects.all()
    serializer_class = ExpenseSerializer
    search_fields = ("note",)
    ordering_fields = ("date", "amount", "created_at")

    def perform_destroy(self, instance):
        with transaction.atomic():
            asset = Asset.objects.select_for_update().get(pk=instance.asset_id)
            asset.balance += instance.amount
            asset.save(update_fields=["balance", "updated_at"])
            instance.delete()