from datetime import date

from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase

from apps.assets.models import Asset


class TransferTests(APITestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="alice", password="secret123"
        )
        self.client.force_authenticate(self.user)

        self.giver = Asset.objects.create(
            user=self.user, name="Bank", opening_balance=100
        )
        self.receiver = Asset.objects.create(
            user=self.user, name="Wallet", opening_balance=0
        )

    def post_transfer(self, amount="20.00", fee=0, giver=None, receiver=None):
        return self.client.post(
            "/api/transfers/",
            {
                "from_asset": (giver or self.giver).id,
                "to_asset": (receiver or self.receiver).id,
                "amount": amount,
                "fee": fee,
            },
            format="json",
        )

    def test_transfer_moves_balance(self):
        response = self.post_transfer("20.00")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.giver.refresh_from_db()
        self.receiver.refresh_from_db()
        self.assertEqual(self.giver.balance, 80)
        self.assertEqual(self.receiver.balance, 20)

    def test_transfer_with_fee(self):
        self.post_transfer("20.00", fee=2)
        self.giver.refresh_from_db()
        self.receiver.refresh_from_db()
        self.assertEqual(self.giver.balance, 80)
        self.assertEqual(self.receiver.balance, 18)

    def test_same_asset_rejected(self):
        response = self.post_transfer(giver=self.giver, receiver=self.giver)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_reverts_balance(self):
        transfer = self.post_transfer("20.00").data
        self.client.delete(f"/api/transfers/{transfer['id']}/")
        self.giver.refresh_from_db()
        self.receiver.refresh_from_db()
        self.assertEqual(self.giver.balance, 100)
        self.assertEqual(self.receiver.balance, 0)

    def test_negative_fee_rejected(self):
        response = self.post_transfer("20.00", fee=-5)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_negative_amount_rejected(self):
        response = self.post_transfer("-20.00")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_amount_rebalances(self):
        transfer = self.post_transfer("20.00").data
        response = self.client.patch(
            f"/api/transfers/{transfer['id']}/",
            {"amount": "25.00"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.giver.refresh_from_db()
        self.receiver.refresh_from_db()
        self.assertEqual(self.giver.balance, 75)
        self.assertEqual(self.receiver.balance, 25)

    def test_update_fee_rebalances(self):
        transfer = self.post_transfer("20.00", fee=2).data
        response = self.client.patch(
            f"/api/transfers/{transfer['id']}/",
            {"fee": "5.00"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.giver.refresh_from_db()
        self.receiver.refresh_from_db()
        self.assertEqual(self.giver.balance, 80)
        self.assertEqual(self.receiver.balance, 15)

    def test_update_changes_assets(self):
        third = Asset.objects.create(
            user=self.user, name="Saving", opening_balance=200
        )
        transfer = self.post_transfer("20.00").data
        response = self.client.patch(
            f"/api/transfers/{transfer['id']}/",
            {
                "from_asset": third.id,
                "to_asset": self.receiver.id,
                "amount": "10.00",
                "fee": 0,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.giver.refresh_from_db()
        self.receiver.refresh_from_db()
        third.refresh_from_db()
        self.assertEqual(self.giver.balance, 100)
        self.assertEqual(self.receiver.balance, 10)
        self.assertEqual(third.balance, 190)