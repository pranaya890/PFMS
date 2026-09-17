from django.conf import settings
from django.db import models
from django.db.models import Sum, F
from django.utils import timezone

from apps.core.models import TimeStampedModel


class Reconciliation(TimeStampedModel):
    """
    A reconciliation check for one asset on one date.

    `expected_balance` is recomputed from recorded transactions:
        opening_balance + incomes - expenses
        + incoming transfers - outgoing transfers

    `statement_balance` is what the user believes the asset really holds
    (e.g. from a bank statement). `status` flags whether they agree.
    """

    PENDING = "pending"
    MATCHED = "matched"
    MISMATCHED = "mismatched"

    STATUSES = [
        (PENDING, "Pending"),
        (MATCHED, "Matched"),
        (MISMATCHED, "Mismatched"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reconciliations",
        verbose_name="Owner",
    )
    asset = models.ForeignKey(
        "assets.Asset",
        on_delete=models.PROTECT,
        related_name="reconciliations",
    )
    expected_balance = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )
    difference = models.DecimalField(
        max_digits=14, decimal_places=2, default=0,
        help_text="expected_balance - statement_balance.",
    )
    statement_balance = models.DecimalField(
        max_digits=14, decimal_places=2, default=0,
        help_text="Balance according to the user/bank statement.",
    )
    status = models.CharField(
        max_length=20, choices=STATUSES, default=PENDING
    )
    reconciled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "reconciliations"
        ordering = ["-created_at"]
        verbose_name = "Reconciliation"
        verbose_name_plural = "Reconciliations"

    def __str__(self):
        return f"{self.asset} @ {self.status}"

    @classmethod
    def compute_expected(cls, asset):
        """Recompute the expected balance for an asset from its ledger."""
        incomes = asset.incomes.aggregate(total=Sum("amount"))["total"] or 0
        expenses = asset.expenses.aggregate(total=Sum("amount"))["total"] or 0
        received = asset.incoming_transfers.aggregate(
            total=Sum(F("amount") - F("fee"))
        )["total"] or 0
        sent = asset.outgoing_transfers.aggregate(total=Sum("amount"))["total"] or 0

        return (
            asset.opening_balance + incomes - expenses + received - sent
        )

    def evaluate(self):
        self.expected_balance = self.compute_expected(self.asset)
        self.difference = self.expected_balance - self.statement_balance
        self.status = self.MATCHED if self.difference == 0 else self.MISMATCHED
        self.reconciled_at = timezone.now()
        return self.difference

    def save(self, *args, **kwargs):
        self.evaluate()
        super().save(*args, **kwargs)