from django.contrib import admin

from .models import Asset


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "asset_type",
        "user",
        "currency",
        "balance",
        "is_active",
    )
    list_filter = ("asset_type", "currency", "is_active")
    search_fields = ("name", "notes")
    list_editable = ("is_active",)