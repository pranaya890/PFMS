from rest_framework import permissions


class IsOwner(permissions.BasePermission):
    """
    Object-level permission: only the owner of a record may act on it.
    """

    message = "You do not have permission to access this resource."

    def has_object_permission(self, request, view, obj):
        user_field = getattr(obj, "user", None)
        if user_field is None and hasattr(obj, "asset"):
            user_field = obj.asset.user
        return bool(user_field and user_field == request.user)


class OwnerViewSetMixin:
    """
    Makes a viewset operate only on records owned by the
    authenticated user and stamps new records with that user.
    """

    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)