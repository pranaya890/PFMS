from rest_framework import serializers

from .models import Category


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = (
            "id",
            "name",
            "category_type",
            "color",
            "icon",
            "parent",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate(self, attrs):
        user = self.context["request"].user
        name = attrs.get("name", getattr(self.instance, "name", None))
        category_type = attrs.get(
            "category_type", getattr(self.instance, "category_type", None)
        )

        if self.instance is None and Category.objects.filter(
            user=user, name=name, category_type=category_type
        ).exists():
            raise serializers.ValidationError(
                {"name": "A category with this name and type already exists."}
            )

        return attrs