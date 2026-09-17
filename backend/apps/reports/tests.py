from django.contrib.auth import get_user_model
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from apps.assets.models import Asset
from apps.categories.models import Category
from apps.expenses.models import Expense
from apps.income.models import Income


class ReportTests(APITestCase):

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
            asset=self.asset, amount=150, date=self.today,
        )
        Expense.objects.create(
            user=self.user, category=self.exp_cat,
            asset=self.asset, amount=60, date=self.today,
        )

    def test_monthly_summary(self):
        response = self.client.get(
            "/api/reports/monthly-summary/",
            {
                "year": self.today.year,
                "month": self.today.month,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total_income"], "150.00")
        self.assertEqual(response.data["total_expense"], "60.00")
        self.assertEqual(response.data["savings"], "90.00")

    def test_csv_export(self):
        response = self.client.get("/api/reports/export/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response["Content-Type"], "text/csv"
        )
        body = response.content.decode()
        self.assertIn("income", body)
        self.assertIn("expense", body)
        self.assertIn("150.00", body)
        self.assertIn("-60.00", body)

    def test_csv_export_type_filter(self):
        response = self.client.get("/api/reports/export/?type=income")
        body = response.content.decode()
        self.assertIn("income", body)
        self.assertNotIn("expense", body)

    def test_invalid_query_params_fall_back_to_defaults(self):
        response = self.client.get(
            "/api/reports/monthly-summary/",
            {"year": "not-a-number", "month": "xyz"},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["year"], self.today.year)
        self.assertEqual(response.data["month"], self.today.month)