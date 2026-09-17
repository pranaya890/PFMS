from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Category


class CategoryTests(APITestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="alice", password="secret123"
        )
        self.other = get_user_model().objects.create_user(
            username="bob", password="secret123"
        )
        self.client.force_authenticate(self.user)

    def test_create_category(self):
        response = self.client.post(
            "/api/categories/",
            {"name": "Food", "category_type": "expense", "color": "#ef4444"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["name"], "Food")

    def test_duplicate_category_rejected(self):
        Category.objects.create(
            user=self.user, name="Food", category_type="expense"
        )
        response = self.client.post(
            "/api/categories/",
            {"name": "Food", "category_type": "expense"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_ownership_isolation(self):
        Category.objects.create(
            user=self.other, name="ExclusiveToBob", category_type="income"
        )
        response = self.client.get("/api/categories/")
        # System (global) categories ARE visible… even to a brand-new user,
        # so the count is no longer 0. What must never happen is leaking
        # another user's privately owned category.
        self.assertNotIn(
            "ExclusiveToBob",
            [c["name"] for c in response.data["results"]],
        )

    def test_system_categories_visible_but_read_only(self):
        system = Category.objects.create(
            user=None, name="General", category_type="expense"
        )
        listing = self.client.get("/api/categories/")
        self.assertIn(
            system.id, [c["id"] for c in listing.data["results"]]
        )
        update = self.client.patch(
            f"/api/categories/{system.id}/", {"name": "Hacked"}, format="json"
        )
        self.assertEqual(update.status_code, status.HTTP_403_FORBIDDEN)

    def test_crud_update_delete(self):
        response = self.client.post(
            "/api/categories/",
            {"name": "Food", "category_type": "expense"},
            format="json",
        )
        pk = response.data["id"]

        update = self.client.patch(
            f"/api/categories/{pk}/", {"color": "#22c55e"}, format="json"
        )
        self.assertEqual(update.status_code, status.HTTP_200_OK)

        delete = self.client.delete(f"/api/categories/{pk}/")
        self.assertEqual(delete.status_code, status.HTTP_204_NO_CONTENT)