from django_filters import rest_framework as filters

from .models import Category


class CategoryFilter(filters.FilterSet):
    category_type = filters.ChoiceFilter(
        choices=Category.CATEGORY_TYPES
    )

    class Meta:
        model = Category
        fields = {
            "category_type": ["exact"],
            "is_active": ["exact"],
            "parent": ["isnull", "exact"],
        }