from django.db import transaction
from rest_framework import serializers

from apps.assets.models import Asset

from .models import Income


class IncomeSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    asset_name = serializers.CharField(source="asset.name", read_only=True)

    class Meta:
        model = Income
        fields = (
            "id",
            "category",
            "category_name",
            "asset",
            "asset_name",
            "amount",
            "source",
            "date",
            "note",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate(self, attrs):
        user = self.context["request"].user
        category = attrs.get("category", getattr(self.instance, "category", None))
        asset = attrs.get("asset", getattr(self.instance, "asset", None))

        if category:
            if category.category_type != "income":
                raise serializers.ValidationError(
                    {"category": "Category must be a valid income category."}
                )
            if category.user is not None and category.user_id != user.pk:
                raise serializers.ValidationError(
                    {"category": "Category does not belong to you."}
                )
        if asset and asset.user_id != user.pk:
            raise serializers.ValidationError(
                {"asset": "Asset does not belong to you."}
            )
        return attrs

    def create(self, validated_data):
        with transaction.atomic():
            asset = Asset.objects.select_for_update().get(pk=validated_data["asset"].pk)
            validated_data["asset"] = asset
            instance = super().create(validated_data)
            asset.balance += instance.amount
            asset.save(update_fields=["balance", "updated_at"])
            return instance

    def update(self, instance, validated_data):
        with transaction.atomic():
            old_amount = instance.amount
            old_asset = Asset.objects.select_for_update().get(pk=instance.asset_id)
            new_asset = validated_data.get("asset", old_asset)
            if new_asset.pk != old_asset.pk:
                new_asset = Asset.objects.select_for_update().get(pk=new_asset.pk)

            old_asset.balance -= old_amount
            old_asset.save(update_fields=["balance", "updated_at"])

            validated_data["asset"] = new_asset
            instance = super().update(instance, validated_data)

            new_asset.balance += instance.amount
            new_asset.save(update_fields=["balance", "updated_at"])
            return instance