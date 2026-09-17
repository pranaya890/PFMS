from django.contrib.auth import get_user_model
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from apps.assets.models import Asset
from apps.categories.models import Category


class DashboardTests(APITestCase):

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

        self.bank = self.client.post(
            "/api/assets/",
            {"name": "Bank", "asset_type": "bank", "opening_balance": "100.00"},
            format="json",
        ).data
        self.wallet = self.client.post(
            "/api/assets/",
            {"name": "Wallet", "asset_type": "cash", "opening_balance": "50.00"},
            format="json",
        ).data

        self.client.post(
            "/api/income/",
            {
                "category": self.inc_cat.id,
                "asset": self.bank["id"],
                "amount": "200.00",
            },
            format="json",
        )
        self.client.post(
            "/api/expenses/",
            {
                "category": self.exp_cat.id,
                "asset": self.bank["id"],
                "amount": "80.00",
            },
            format="json",
        )
        self.client.post(
            "/api/expenses/",
            {
                "category": self.exp_cat.id,
                "asset": self.wallet["id"],
                "amount": "20.00",
            },
            format="json",
        )

    def test_summary_totals(self):
        response = self.client.get("/api/dashboard/summary/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.data
        self.assertEqual(data["total_balance"], "250.00")
        self.assertEqual(data["month_income"], "200.00")
        self.assertEqual(data["month_expense"], "100.00")
        self.assertEqual(data["month_savings"], "100.00")

    def test_summary_requires_auth(self):
        self.client.force_authenticate(None)
        response = self.client.get("/api/dashboard/summary/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)