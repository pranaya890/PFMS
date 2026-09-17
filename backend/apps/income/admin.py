from django.contrib import admin

from .models import Income


@admin.register(Income)
class IncomeAdmin(admin.ModelAdmin):
    list_display = ("user", "amount", "asset", "category", "source", "date")
    list_filter = ("date", "category")
    search_fields = ("source", "note")
    date_hierarchy = "date"