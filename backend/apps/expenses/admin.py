from django.contrib import admin

from .models import Expense


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ("user", "amount", "asset", "category", "date")
    list_filter = ("date", "category")
    search_fields = ("note",)
    date_hierarchy = "date"