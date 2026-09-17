from django_filters import rest_framework as filters

from .models import Asset


class AssetFilter(filters.FilterSet):
    class Meta:
        model = Asset
        fields = {
            "asset_type": ["exact"],
            "currency": ["exact"],
            "is_active": ["exact"],
        }