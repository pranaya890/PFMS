from django.contrib.auth import get_user_model
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from apps.assets.models import Asset
from apps.categories.models import Category
from apps.expenses.models import Expense
from apps.income.models import Income


class AnalyticsTests(APITestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="alice", password="secret123"
        )
        self.client.force_authenticate(self.user)

        self.inc_cat = Category.objects.create(
            user=self.user, name="Salary", category_type="income"
        )
        self.exp_cat = Category.objects.create(
            user=self.user, name="Food", category_type="expense"
        )
        self.asset = Asset.objects.create(
            user=self.user, name="Bank", opening_balance=100
        )

        self.today = timezone.localdate()
        Income.objects.create(
            user=self.user, category=self.inc_cat,
            asset=self.asset, amount=200, date=self.today,
        )
        Expense.objects.create(
            user=self.user, category=self.exp_cat,
            asset=self.asset, amount=80, date=self.today,
        )

    def test_expense_trends(self):
        response = self.client.get(
            "/api/analytics/expense-trends/", {"months": 3}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["months"]), 3)
        current_month = response.data["months"][-1]
        self.assertEqual(current_month["expense"], "80.00")
        self.assertEqual(current_month["income"], "200.00")
        self.assertAlmostEqual(current_month["savings_rate"], 60.0, places=1)

    def test_invalid_months_param_falls_back(self):
        response = self.client.get(
            "/api/analytics/expense-trends/", {"months": "abc"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["months"]), 6)
        response = self.client.get(
            "/api/analytics/expense-trends/", {"months": "999"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["months"]), 36)

    def test_category_breakdown(self):
        response = self.client.get(
            "/api/analytics/spending-by-category/",
            {
                "start": self.today.isoformat(),
                "end": self.today.isoformat(),
            },
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["breakdown"]), 1)
        item = response.data["breakdown"][0]
        self.assertEqual(item["total"], "80.00")
        self.assertEqual(item["share"], 100.0)