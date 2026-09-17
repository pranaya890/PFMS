from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel


class Income(TimeStampedModel):
    """Money received into an asset."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="incomes",
        verbose_name="Owner",
    )
    category = models.ForeignKey(
        "categories.Category",
        on_delete=models.PROTECT,
        related_name="incomes",
        limit_choices_to={"category_type": "income"},
    )
    asset = models.ForeignKey(
        "assets.Asset",
        on_delete=models.PROTECT,
        related_name="incomes",
    )
    amount = models.DecimalField(
        max_digits=14, decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    source = models.CharField(max_length=120, blank=True)
    date = models.DateField(default=timezone.localdate)
    note = models.TextField(blank=True)

    class Meta:
        db_table = "income"
        ordering = ["-date", "-created_at"]
        verbose_name = "Income"
        verbose_name_plural = "Incomes"

    def __str__(self):
        return f"{self.amount} -> {self.asset} ({self.date})"