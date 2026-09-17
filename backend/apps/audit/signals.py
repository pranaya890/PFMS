from django.db.models.signals import post_delete, post_save

from apps.assets.models import Asset
from apps.categories.models import Category
from apps.expenses.models import Expense
from apps.income.models import Income
from apps.transfers.models import Transfer

from .models import AuditLog

TRACKED_MODELS = [Asset, Category, Income, Expense, Transfer]


def _summarize(instance):
    name = getattr(instance, "name", None)
    amount = getattr(instance, "amount", None)
    if name:
        return str(name)
    if amount is not None:
        date = getattr(instance, "date", None)
        return f"{instance.amount} {date}"
    return str(instance)


def _record(sender, instance, action):
    user = getattr(instance, "user", None) or getattr(
        getattr(instance, "asset", None), "user", None
    )
    AuditLog.objects.create(
        user=user,
        action=action,
        model_name=sender.__name__,
        object_id=instance.pk,
        summary=_summarize(instance),
    )


def _on_save(sender, instance, created, **kwargs):
    _record(
        sender, instance,
        AuditLog.CREATED if created else AuditLog.UPDATED,
    )


def _on_delete(sender, instance, **kwargs):
    _record(sender, instance, AuditLog.DELETED)


def register_audit_signals():
    for model in TRACKED_MODELS:
        post_save.connect(_on_save, sender=model, weak=False)
        post_delete.connect(_on_delete, sender=model, weak=False)