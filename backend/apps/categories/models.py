from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Category(TimeStampedModel):
    """Income / expense / transfer category."""

    INCOME = "income"
    EXPENSE = "expense"
    TRANSFER = "transfer"

    CATEGORY_TYPES = [
        (INCOME, "Income"),
        (EXPENSE, "Expense"),
        (TRANSFER, "Transfer"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="categories",
        null=True,
        blank=True,
        verbose_name="Owner",
        help_text=(
            "The user this category belongs to. A null user means a "
            "system/global category shared by everyone."
        ),
    )
    name = models.CharField(max_length=100)
    category_type = models.CharField(
        max_length=20, choices=CATEGORY_TYPES, default=EXPENSE
    )
    color = models.CharField(
        max_length=7, default="#64748b", help_text="Hex color, e.g. #0ea5e9"
    )
    icon = models.CharField(
        max_length=64, blank=True, help_text="Icon name or emoji"
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "categories"
        ordering = ["category_type", "name"]
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        return f"{self.name} ({self.get_category_type_display()})"