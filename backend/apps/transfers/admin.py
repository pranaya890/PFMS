from django.contrib import admin

from .models import Transfer


@admin.register(Transfer)
class TransferAdmin(admin.ModelAdmin):
    list_display = ("user", "amount", "from_asset", "to_asset", "fee", "date")
    list_filter = ("date",)
    search_fields = ("note",)
    date_hierarchy = "date"