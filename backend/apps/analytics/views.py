from django.db.models import Sum
from django.utils import timezone

from drf_spectacular.utils import extend_schema
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from apps.core.utils import fmt_money, parse_int_param
from apps.income.models import Income
from apps.expenses.models import Expense

from .serializers import CategoryBreakdownSerializer, TrendsSerializer


def last_months(count, ref=None):
    """Yield (year, month) tuples for the last `count` months ending at ref."""
    ref = ref or timezone.localdate()
    year, month = ref.year, ref.month
    months = []
    for _ in range(count):
        months.append((year, month))
        month -= 1
        if month == 0:
            month, year = 12, year - 1
    return list(reversed(months))


class TrendsView(GenericAPIView):
    """
    GET /api/analytics/expense-trends/?months=6

    Monthly totals for income, expense and savings rate.
    """

    serializer_class = TrendsSerializer

    def get(self, request):
        user = request.user
        months = parse_int_param(
            request.query_params.get("months"), 6, minimum=1, maximum=36
        )

        series = []
        for year, month in last_months(months):
            income = (
                Income.objects.filter(
                    user=user, date__year=year, date__month=month
                ).aggregate(total=Sum("amount"))["total"]
                or 0
            )
            expense = (
                Expense.objects.filter(
                    user=user, date__year=year, date__month=month
                ).aggregate(total=Sum("amount"))["total"]
                or 0
            )
            savings_rate = (
                round((income - expense) / income * 100, 1)
                if income > 0 else 0
            )
            series.append(
                {
                    "year": year,
                    "month": month,
                    "income": fmt_money(income),
                    "expense": fmt_money(expense),
                    "savings_rate": savings_rate,
                }
            )

        return Response({"months": series})


class CategoryBreakdownView(GenericAPIView):
    """
    GET /api/analytics/spending-by-category/?type=&start=&end=

    Total and percentage share of each category for the date range
    (defaults to the current month, type defaults to expense).
    """

    serializer_class = CategoryBreakdownSerializer

    def get(self, request):
        user = request.user
        today = timezone.localdate()
        kind = request.query_params.get("type", "expense")
        start = request.query_params.get("start")
        end = request.query_params.get("end")

        if not start and not end:
            start = today.replace(day=1)
            end = today

        if kind == "income":
            qs = Income.objects.filter(user=user)
        else:
            qs = Expense.objects.filter(user=user)

        qs = qs.filter(date__gte=start, date__lte=end)

        breakdown = list(
            qs.values("category__name").annotate(total=Sum("amount")).order_by("-total")
        )

        grand_total = sum(
            (row["total"] for row in breakdown), start=0
        ) or 0
        for item in breakdown:
            total = item["total"]
            item["total"] = fmt_money(total)
            item["share"] = (
                round(float(total) / float(grand_total) * 100, 1)
                if grand_total else 0
            )

        return Response(
            {
                "type": "income" if kind == "income" else "expense",
                "start": start,
                "end": end,
                "grand_total": fmt_money(grand_total),
                "breakdown": breakdown,
            }
        )
