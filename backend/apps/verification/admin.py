from django.contrib import admin

from .models import Reconciliation


@admin.register(Reconciliation)
class ReconciliationAdmin(admin.ModelAdmin):
    list_display = (
        "asset",
        "user",
        "expected_balance",
        "statement_balance",
        "difference",
        "status",
        "reconciled_at",
    )
    list_filter = ("status", "reconciled_at")
    readonly_fields = (
        "expected_balance",
        "difference",
        "status",
        "reconciled_at",
    )