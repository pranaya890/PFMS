from django.contrib.auth import get_user_model
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from apps.assets.models import Asset
from apps.categories.models import Category

from .models import AuditLog


class AuditTests(APITestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="alice", password="secret123"
        )
        self.client.force_authenticate(self.user)
        AuditLog.objects.all().delete()

    def test_create_asset_records_audit(self):
        response = self.client.post(
            "/api/assets/",
            {"name": "Bank", "asset_type": "bank"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(AuditLog.objects.count(), 1)
        log = AuditLog.objects.first()
        self.assertEqual(log.action, "created")
        self.assertEqual(log.model_name, "Asset")
        self.assertEqual(log.object_id, response.data["id"])

    def test_update_and_delete_audit(self):
        asset = Asset.objects.create(
            user=self.user, name="Bank", opening_balance=10
        )
        initial_count = AuditLog.objects.count()

        self.client.patch(
            f"/api/assets/{asset.id}/",
            {"name": "My Bank"},
            format="json",
        )
        self.assertEqual(AuditLog.objects.count(), initial_count + 1)
        self.assertEqual(
            AuditLog.objects.latest("created_at").action, "updated"
        )

        self.client.delete(f"/api/assets/{asset.id}/")
        self.assertEqual(AuditLog.objects.count(), initial_count + 2)
        self.assertEqual(
            AuditLog.objects.latest("created_at").action, "deleted"
        )

    def test_api_readonly(self):
        log = AuditLog.objects.create(
            user=self.user,
            action="created",
            model_name="Asset",
            object_id=1,
            summary="Test",
        )
        response = self.client.get(f"/api/audit/{log.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.post(
            "/api/audit/",
            {"action": "created", "model_name": "Asset", "object_id": 1},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)