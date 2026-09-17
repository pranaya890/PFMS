from datetime import date

from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase

from apps.assets.models import Asset
from apps.categories.models import Category


class ExpenseTests(APITestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="alice", password="secret123"
        )
        self.client.force_authenticate(self.user)

        self.category = Category.objects.create(
            user=self.user, name="Food", category_type="expense"
        )
        self.asset = Asset.objects.create(
            user=self.user, name="Bank", opening_balance=100
        )

    def post_expense(self, amount="30.00"):
        return self.client.post(
            "/api/expenses/",
            {
                "category": self.category.id,
                "asset": self.asset.id,
                "amount": amount,
            },
            format="json",
        )

    def test_create_decreases_balance(self):
        response = self.post_expense("40.00")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.asset.refresh_from_db()
        self.assertEqual(self.asset.balance, 60)

    def test_update_adjusts_balance(self):
        expense = self.post_expense("40.00").data
        response = self.client.patch(
            f"/api/expenses/{expense['id']}/",
            {"amount": "10.00"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.asset.refresh_from_db()
        self.assertEqual(self.asset.balance, 90)

    def test_delete_increases_balance(self):
        expense = self.post_expense("40.00").data
        self.client.delete(f"/api/expenses/{expense['id']}/")
        self.asset.refresh_from_db()
        self.assertEqual(self.asset.balance, 100)

    def test_income_category_rejected_for_expense(self):
        income_cat = Category.objects.create(
            user=self.user, name="Salary", category_type="income"
        )
        response = self.client.post(
            "/api/expenses/",
            {
                "category": income_cat.id,
                "asset": self.asset.id,
                "amount": "10.00",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)