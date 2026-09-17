from rest_framework import serializers

from .models import Reconciliation


class ReconciliationSerializer(serializers.ModelSerializer):
    asset_name = serializers.CharField(source="asset.name", read_only=True)
    difference = serializers.DecimalField(
        max_digits=14, decimal_places=2, read_only=True
    )

    class Meta:
        model = Reconciliation
        fields = (
            "id",
            "asset",
            "asset_name",
            "expected_balance",
            "statement_balance",
            "difference",
            "status",
            "reconciled_at",
            "created_at",
        )
        read_only_fields = (
            "id",
            "expected_balance",
            "difference",
            "status",
            "reconciled_at",
            "created_at",
        )

    def validate(self, attrs):
        asset = attrs.get("asset")
        if asset and asset.user != self.context["request"].user:
            raise serializers.ValidationError(
                {"asset": "Asset does not belong to you."}
            )
        return attrs

    def create(self, validated_data):
        reconciliation = Reconciliation.objects.create(**validated_data)
        return reconciliation