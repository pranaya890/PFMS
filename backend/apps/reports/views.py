import csv

from django.db.models import Sum
from django.http import HttpResponse
from django.utils import timezone

from drf_spectacular.utils import extend_schema
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from apps.core.utils import fmt_money, parse_int_param
from apps.income.models import Income
from apps.expenses.models import Expense
from apps.transfers.models import Transfer

from .serializers import EmptySerializer, MonthlySummarySerializer


class MonthlySummaryView(GenericAPIView):
    """
    GET /api/reports/monthly-summary/?year=&month=

    Aggregated income/expense for the given month (defaults to current).
    """

    serializer_class = MonthlySummarySerializer

    def get(self, request):
        user = request.user
        today = timezone.localdate()

        year = parse_int_param(request.query_params.get("year"), today.year)
        month = parse_int_param(request.query_params.get("month"), today.month)

        incomes = Income.objects.filter(
            user=user, date__year=year, date__month=month
        )
        expenses = Expense.objects.filter(
            user=user, date__year=year, date__month=month
        )

        total_income = incomes.aggregate(total=Sum("amount"))["total"] or 0
        total_expense = expenses.aggregate(total=Sum("amount"))["total"] or 0

        income_by_category = (
            incomes.values("category__name", "category__color")
            .annotate(total=Sum("amount"))
            .order_by("-total")
        )
        expense_by_category = (
            expenses.values("category__name", "category__color")
            .annotate(total=Sum("amount"))
            .order_by("-total")
        )

        return Response(
            {
                "year": year,
                "month": month,
                "total_income": fmt_money(total_income),
                "total_expense": fmt_money(total_expense),
                "savings": fmt_money(total_income - total_expense),
                "income_by_category": [
                    {
                        "name": row["category__name"],
                        "color": row["category__color"],
                        "total": fmt_money(row["total"]),
                    }
                    for row in income_by_category
                ],
                "expense_by_category": [
                    {
                        "name": row["category__name"],
                        "color": row["category__color"],
                        "total": fmt_money(row["total"]),
                    }
                    for row in expense_by_category
                ],
            }
        )

class LedgerExportView(GenericAPIView):
    """
    GET /api/reports/export/?start=&end=&type=

    CSV export of transactions between start and end dates.
    `type` may be income|expense|transfer (default: all).
    """

    serializer_class = EmptySerializer

    @extend_schema(responses={(200, "text/csv"): bytes})
    def get(self, request):
        user = request.user
        start = request.query_params.get("start")
        end = request.query_params.get("end")
        kind = request.query_params.get("type", "").lower()

        income_qs = Income.objects.filter(user=user)
        expense_qs = Expense.objects.filter(user=user)
        transfer_qs = Transfer.objects.filter(user=user)

        if start:
            income_qs = income_qs.filter(date__gte=start)
            expense_qs = expense_qs.filter(date__gte=start)
            transfer_qs = transfer_qs.filter(date__gte=start)
        if end:
            income_qs = income_qs.filter(date__lte=end)
            expense_qs = expense_qs.filter(date__lte=end)
            transfer_qs = transfer_qs.filter(date__lte=end)

        rows = []
        if kind in ("", "income"):
            for inc in income_qs.select_related("category", "asset"):
                rows.append(
                    ("income", inc.date, inc.category.name,
                     inc.source, inc.asset.name, inc.amount, inc.note)
                )
        if kind in ("", "expense"):
            for exp in expense_qs.select_related("category", "asset"):
                rows.append(
                    ("expense", exp.date, exp.category.name,
                     "", exp.asset.name, -abs(exp.amount), exp.note)
                )
        if kind in ("", "transfer"):
            for tr in transfer_qs.select_related("from_asset", "to_asset"):
                rows.append(
                    ("transfer", tr.date, f"{tr.from_asset.name} -> {tr.to_asset.name}",
                     "", "", tr.amount, tr.note)
                )

        rows.sort(key=lambda r: (r[1], r[0]))

        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="pfms_ledger.csv"'

        writer = csv.writer(response)
        writer.writerow(
            ["type", "date", "category/target", "source", "asset", "amount", "note"]
        )
        writer.writerows(rows)

        return response