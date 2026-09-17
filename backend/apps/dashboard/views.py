from django.db.models import Sum
from django.utils import timezone

from drf_spectacular.utils import extend_schema
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from apps.core.utils import fmt_money
from apps.income.models import Income
from apps.expenses.models import Expense
from apps.transfers.models import Transfer
from apps.assets.models import Asset

from .serializers import DashboardSummarySerializer


class SummaryView(GenericAPIView):
    """
    GET /api/dashboard/summary/

    Returns current financial snapshot for the authenticated user.
    """

    serializer_class = DashboardSummarySerializer
    filterset_class = None

    @extend_schema(tags=["dashboard"])
    def get(self, request):
        user = request.user
        now = timezone.localdate()
        year, month = now.year, now.month

        total_balance = (
            Asset.objects.filter(user=user, is_active=True)
            .aggregate(total=Sum("balance"))["total"]
            or 0
        )

        month_income = (
            Income.objects.filter(
                user=user, date__year=year, date__month=month
            ).aggregate(total=Sum("amount"))["total"]
            or 0
        )
        month_expense = (
            Expense.objects.filter(
                user=user, date__year=year, date__month=month
            ).aggregate(total=Sum("amount"))["total"]
            or 0
        )
        month_transfer = (
            Transfer.objects.filter(
                user=user, date__year=year, date__month=month
            ).aggregate(total=Sum("amount"))["total"]
            or 0
        )

        expense_by_category = (
            Expense.objects.filter(
                user=user, date__year=year, date__month=month
            )
            .values("category__name", "category__color")
            .annotate(total=Sum("amount"))
            .order_by("-total")[:5]
        )

        recent_income = (
            Income.objects.filter(user=user)
            .select_related("category", "asset")
            .order_by("-date", "-created_at")[:5]
            .values("id", "amount", "source", "date",
                    "category__name", "asset__name")
        )
        recent_expense = (
            Expense.objects.filter(user=user)
            .select_related("category", "asset")
            .order_by("-date", "-created_at")[:5]
            .values("id", "amount", "date",
                    "category__name", "asset__name")
        )
        recent_transfer = (
            Transfer.objects.filter(user=user)
            .select_related("from_asset", "to_asset")
            .order_by("-date", "-created_at")[:5]
            .values("id", "amount", "date",
                    "from_asset__name", "to_asset__name")
        )

        assets = list(
            Asset.objects.filter(user=user, is_active=True)
            .order_by("-balance")
            .values("id", "name", "asset_type", "currency", "balance")
        )

        return Response(
            {
                "total_balance": fmt_money(total_balance),
                "month_income": fmt_money(month_income),
                "month_expense": fmt_money(month_expense),
                "month_transfer": fmt_money(month_transfer),
                "month_savings": fmt_money(month_income - month_expense),
                "expense_by_category": [
                    {
                        "category__name": row["category__name"],
                        "category__color": row["category__color"],
                        "total": fmt_money(row["total"]),
                    }
                    for row in expense_by_category
                ],
                "recent_income": list(recent_income),
                "recent_expense": list(recent_expense),
                "recent_transfer": list(recent_transfer),
                "assets": [
                    {**asset, "balance": fmt_money(asset["balance"])}
                    for asset in assets
                ],
            }
        )