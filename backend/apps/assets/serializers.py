from rest_framework import serializers

from .models import Asset


class AssetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asset
        fields = (
            "id",
            "name",
            "asset_type",
            "currency",
            "opening_balance",
            "balance",
            "notes",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "balance", "created_at", "updated_at")

    def validate(self, attrs):
        user = self.context["request"].user
        if self.instance is None:
            if Asset.objects.filter(
                user=user, name=attrs.get("name")
            ).exists():
                raise serializers.ValidationError(
                    {"name": "You already have an asset with this name."}
                )
        return attrs

    def create(self, validated_data):
        opened = validated_data.get("opening_balance", 0)
        validated_data["balance"] = opened
        return super().create(validated_data)