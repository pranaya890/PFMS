from django.db import transaction
from rest_framework import serializers

from apps.assets.models import Asset

from .models import Transfer


class TransferSerializer(serializers.ModelSerializer):
    from_asset_name = serializers.CharField(
        source="from_asset.name", read_only=True
    )
    to_asset_name = serializers.CharField(source="to_asset.name", read_only=True)

    class Meta:
        model = Transfer
        fields = (
            "id",
            "from_asset",
            "from_asset_name",
            "to_asset",
            "to_asset_name",
            "amount",
            "fee",
            "date",
            "note",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate(self, attrs):
        user = self.context["request"].user
        from_asset = attrs.get(
            "from_asset", getattr(self.instance, "from_asset", None)
        )
        to_asset = attrs.get("to_asset", getattr(self.instance, "to_asset", None))

        if from_asset and from_asset.user != user:
            raise serializers.ValidationError(
                {"from_asset": "Asset does not belong to you."}
            )
        if to_asset and to_asset.user != user:
            raise serializers.ValidationError(
                {"to_asset": "Asset does not belong to you."}
            )
        if (
            from_asset
            and to_asset
            and from_asset.pk == to_asset.pk
        ):
            raise serializers.ValidationError(
                {"to_asset": "Source and destination assets must differ."}
            )
        return attrs

    def create(self, validated_data):
        with transaction.atomic():
            src = Asset.objects.select_for_update().get(pk=validated_data["from_asset"].pk)
            dst = Asset.objects.select_for_update().get(pk=validated_data["to_asset"].pk)
            validated_data["from_asset"] = src
            validated_data["to_asset"] = dst

            instance = super().create(validated_data)

            src.balance -= instance.amount
            dst.balance += instance.amount - instance.fee
            Asset.objects.filter(pk=src.pk).update(
                balance=src.balance, updated_at=src.updated_at
            )
            Asset.objects.filter(pk=dst.pk).update(
                balance=dst.balance, updated_at=dst.updated_at
            )
            return instance

    def update(self, instance, validated_data):
        with transaction.atomic():
            old_amount = instance.amount
            old_fee = instance.fee
            old_from_id = instance.from_asset_id
            old_to_id = instance.to_asset_id

            new_from = validated_data.get("from_asset", instance.from_asset)
            new_to = validated_data.get("to_asset", instance.to_asset)
            new_amount = validated_data.get("amount", instance.amount)
            new_fee = validated_data.get("fee", instance.fee)

            # Lock every affected asset once, in a deterministic order, then
            # reverse the old transfer and apply the new one on top so the
            # final balances are computed from the live (post-reversal) values.
            impacted_ids = sorted({old_from_id, old_to_id, new_from.pk, new_to.pk})
            assets = {
                row.pk: row
                for row in Asset.objects.select_for_update().filter(
                    pk__in=impacted_ids
                )
            }

            assets[old_from_id].balance += old_amount
            assets[old_to_id].balance -= old_amount - old_fee

            assets[new_from.pk].balance -= new_amount
            assets[new_to.pk].balance += new_amount - new_fee

            for pk, asset in assets.items():
                Asset.objects.filter(pk=pk).update(
                    balance=asset.balance, updated_at=asset.updated_at
                )

            validated_data["from_asset"] = assets[new_from.pk]
            validated_data["to_asset"] = assets[new_to.pk]
            return super().update(instance, validated_data)