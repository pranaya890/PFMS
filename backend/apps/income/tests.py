from datetime import date

from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase

from apps.assets.models import Asset
from apps.categories.models import Category


class IncomeTests(APITestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="alice", password="secret123"
        )
        self.other = get_user_model().objects.create_user(
            username="bob", password="secret123"
        )
        self.client.force_authenticate(self.user)

        self.category = Category.objects.create(
            user=self.user, name="Salary", category_type="income"
        )
        self.asset = Asset.objects.create(
            user=self.user, name="Bank", opening_balance=100
        )

    def post_income(self, amount="50.00", asset=None, category=None):
        return self.client.post(
            "/api/income/",
            {
                "category": (category or self.category).id,
                "asset": (asset or self.asset).id,
                "amount": amount,
            },
            format="json",
        )

    def test_create_increases_balance(self):
        response = self.post_income("60.00")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.asset.refresh_from_db()
        self.assertEqual(self.asset.balance, 160)

    def test_update_adjusts_balance(self):
        income = self.post_income("50.00").data
        response = self.client.patch(
            f"/api/income/{income['id']}/",
            {"amount": "30.00"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.asset.refresh_from_db()
        self.assertEqual(self.asset.balance, 130)

    def test_delete_decreases_balance(self):
        income = self.post_income("50.00").data
        response = self.client.delete(f"/api/income/{income['id']}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.asset.refresh_from_db()
        self.assertEqual(self.asset.balance, 100)

    def test_foreign_asset_rejected(self):
        foreign_asset = Asset.objects.create(
            user=self.other, name="Bob Bank"
        )
        response = self.post_income(asset=foreign_asset)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_ownership_isolation(self):
        from .models import Income
        Income.objects.create(
            user=self.other,
            category=self.category,
            asset=self.asset,
            amount=10,
            date=date.today(),
        )
        response = self.client.get("/api/income/")
        self.assertEqual(response.data["count"], 0)