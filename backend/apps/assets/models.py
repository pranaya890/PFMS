from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Asset(TimeStampedModel):
    """
    A financial account the user tracks (bank, cash, e-wallet, card...).

    `balance` is the live, tracked balance that income/expense/transfer
    operations adjust. It is intended to equal:

        opening_balance + incomes - expenses
        + incoming transfers - outgoing transfers

    The verification app checks that invariant and flags drift.
    """

    BANK = "bank"
    CASH = "cash"
    EWALLET = "ewallet"
    CARD = "card"
    LOAN = "loan"
    INVESTMENT = "investment"
    OTHER = "other"

    ASSET_TYPES = [
        (BANK, "Bank"),
        (CASH, "Cash"),
        (EWALLET, "E-wallet"),
        (CARD, "Card"),
        (LOAN, "Loan"),
        (INVESTMENT, "Investment"),
        (OTHER, "Other"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assets",
        verbose_name="Owner",
    )
    name = models.CharField(max_length=100)
    asset_type = models.CharField(
        max_length=20, choices=ASSET_TYPES, default=BANK
    )
    currency = models.CharField(max_length=3, default="NPR")
    opening_balance = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )
    balance = models.DecimalField(
        max_digits=14, decimal_places=2, null=True,
        help_text=(
            "Current tracked balance. On creation it is initialized to "
            "the opening balance."
        ),
    )
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "assets"
        ordering = ["name"]
        verbose_name = "Asset"
        verbose_name_plural = "Assets"

    def __str__(self):
        return f"{self.name} ({self.currency})"

    def save(self, *args, **kwargs):
        if self._state.adding and self.balance is None:
            self.balance = self.opening_balance
        super().save(*args, **kwargs)