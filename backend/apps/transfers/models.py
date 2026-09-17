from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel


class Transfer(TimeStampedModel):
    """Money moved between two of the user's assets."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="transfers",
        verbose_name="Owner",
    )
    from_asset = models.ForeignKey(
        "assets.Asset",
        on_delete=models.PROTECT,
        related_name="outgoing_transfers",
    )
    to_asset = models.ForeignKey(
        "assets.Asset",
        on_delete=models.PROTECT,
        related_name="incoming_transfers",
    )
    amount = models.DecimalField(
        max_digits=14, decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    fee = models.DecimalField(
        max_digits=14, decimal_places=2, default=0,
        validators=[MinValueValidator(0)],
        help_text="Transfer fee deducted from the sending asset.",
    )
    date = models.DateField(default=timezone.localdate)
    note = models.TextField(blank=True)

    class Meta:
        db_table = "transfers"
        ordering = ["-date", "-created_at"]
        verbose_name = "Transfer"
        verbose_name_plural = "Transfers"

    def __str__(self):
        return f"{self.amount}: {self.from_asset} -> {self.to_asset} ({self.date})"