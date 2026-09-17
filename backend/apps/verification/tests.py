from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase

from apps.assets.models import Asset
from apps.categories.models import Category
from apps.income.models import Income


class VerificationTests(APITestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="alice", password="secret123"
        )
        self.client.force_authenticate(self.user)

        self.asset = Asset.objects.create(
            user=self.user, name="Bank", opening_balance=100
        )
        self.category = Category.objects.create(
            user=self.user, name="Salary", category_type="income"
        )

    def reconcile(self, statement):
        return self.client.post(
            "/api/verification/",
            {"asset": self.asset.id, "statement_balance": statement},
            format="json",
        )

    def test_matched_when_ledger_consistent(self):
        Income.objects.create(
            user=self.user,
            category=self.category,
            asset=self.asset,
            amount=50,
        )
        response = self.reconcile("150.00")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "matched")
        self.assertEqual(response.data["difference"], "0.00")

    def test_mismatched_when_ledger_drifts(self):
        Income.objects.create(
            user=self.user,
            category=self.category,
            asset=self.asset,
            amount=50,
        )
        response = self.reconcile("140.00")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "mismatched")
        self.assertEqual(response.data["expected_balance"], "150.00")
        self.assertEqual(response.data["statement_balance"], "140.00")

    def test_foreign_asset_rejected(self):
        other = get_user_model().objects.create_user(
            username="bob", password="secret123"
        )
        foreign = Asset.objects.create(user=other, name="Bob Bank")
        response = self.reconcile("0")
        # change asset to foreign via payload
        response = self.client.post(
            "/api/verification/",
            {"asset": foreign.id, "statement_balance": "0"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_recalculates_to_mismatched(self):
        Income.objects.create(
            user=self.user,
            category=self.category,
            asset=self.asset,
            amount=50,
        )
        created = self.reconcile("150.00").data
        response = self.client.patch(
            f"/api/verification/{created['id']}/",
            {"statement_balance": "140.00"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "mismatched")
        self.assertEqual(response.data["expected_balance"], "150.00")
        self.assertEqual(response.data["statement_balance"], "140.00")
        self.assertEqual(response.data["difference"], "10.00")

    def test_update_recalculates_to_matched(self):
        Income.objects.create(
            user=self.user,
            category=self.category,
            asset=self.asset,
            amount=50,
        )
        created = self.reconcile("140.00").data
        self.assertEqual(created["status"], "mismatched")
        response = self.client.patch(
            f"/api/verification/{created['id']}/",
            {"statement_balance": "150.00"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "matched")
        self.assertEqual(response.data["difference"], "0.00")