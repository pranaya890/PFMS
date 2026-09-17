from rest_framework import viewsets

from apps.core.mixins import IsOwner, OwnerViewSetMixin

from .filters import CategoryFilter
from .models import Category
from .serializers import CategorySerializer


class CategoryViewSet(OwnerViewSetMixin, viewsets.ModelViewSet):
    """
    CRUD for the authenticated user's categories. System-wide
    categories (user=None) are visible but read-only.
    """

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    filterset_class = CategoryFilter
    search_fields = ("name",)
    ordering_fields = ("name", "category_type", "created_at")

    def get_queryset(self):
        qs = Category.objects.filter(
            user__isnull=True
        ) | Category.objects.filter(user=self.request.user)
        return qs.distinct().order_by("category_type", "name")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_object(self):
        obj = super().get_object()
        self.check_object_permissions(self.request, obj)
        return obj