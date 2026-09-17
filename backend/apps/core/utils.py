from decimal import Decimal, InvalidOperation


def fmt_money(value):
    """
    Normalize a numeric aggregate into a consistent two-decimal string
    (e.g. 120, 120.5 or Decimal('120.50') -> "120.50").
    """
    if value is None:
        return "0.00"
    try:
        return str(Decimal(str(value)).quantize(Decimal("0.01")))
    except InvalidOperation:
        return "0.00"


def parse_int_param(value, default, minimum=None, maximum=None):
    """
    Safely parse a query-string integer, returning *default* on
    any failure.  The result is clamped between *minimum* and *maximum*
    when provided.
    """
    try:
        result = int(value) if value is not None else default
    except (TypeError, ValueError):
        result = default
    if minimum is not None:
        result = max(result, minimum)
    if maximum is not None:
        result = min(result, maximum)
    return result


def set_asset_balance(asset, value):
    """
    Update an asset's balance without triggering model-wide
    save side effects. Caller is expected to hold a row lock.
    """
    from apps.assets.models import Asset

    Asset.objects.filter(pk=asset.pk).update(balance=value)