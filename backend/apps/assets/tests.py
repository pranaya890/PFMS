from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Asset


class AssetTests(APITestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="alice", password="secret123"
        )
        self.other = get_user_model().objects.create_user(
            username="bob", password="secret123"
        )
        self.client.force_authenticate(self.user)

    def test_create_asset_sets_balance_from_opening(self):
        response = self.client.post(
            "/api/assets/",
            {"name": "Bank", "asset_type": "bank", "opening_balance": "250.00"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["balance"], "250.00")

    def test_duplicate_asset_name_rejected(self):
        Asset.objects.create(user=self.user, name="Bank")
        response = self.client.post(
            "/api/assets/", {"name": "Bank"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_ownership_isolation(self):
        Asset.objects.create(
            user=self.other, name="Bob Bank", opening_balance=100
        )
        response = self.client.get("/api/assets/")
        for asset in response.data["results"]:
            self.assertNotEqual(asset["name"], "Bob Bank")

    def test_balance_is_read_only(self):
        asset = Asset.objects.create(
            user=self.user, name="Bank", opening_balance=100
        )
        response = self.client.patch(
            f"/api/assets/{asset.id}/",
            {"balance": "99999.00"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["balance"], "100.00")