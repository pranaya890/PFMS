from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase


class AuthFlowTests(APITestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="alice", password="secret123", email="alice@example.com"
        )

    def register(self, username="bob", password="secret123"):
        return self.client.post(
            "/api/auth/register/",
            {
                "username": username,
                "email": f"{username}@example.com",
                "password": password,
                "password2": password,
            },
            format="json",
        )

    def test_register_success(self):
        response = self.register()
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertTrue(get_user_model().objects.filter(username="bob").exists())

    def test_register_password_mismatch(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "bob",
                "email": "bob@example.com",
                "password": "secret123",
                "password2": "different1",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_success_and_profile(self):
        response = self.client.post(
            "/api/auth/login/",
            {"username": "alice", "password": "secret123"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        token = response.data["access"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        profile = self.client.get("/api/auth/profile/")
        self.assertEqual(profile.status_code, status.HTTP_200_OK)
        self.assertEqual(profile.data["username"], "alice")

    def test_login_wrong_password(self):
        response = self.client.post(
            "/api/auth/login/",
            {"username": "alice", "password": "wrongpass"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_protected_requires_auth(self):
        response = self.client.get("/api/auth/profile/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_and_logout(self):
        login = self.client.post(
            "/api/auth/login/",
            {"username": "alice", "password": "secret123"},
            format="json",
        )
        refresh = login.data["refresh"]

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {login.data['access']}"
        )
        refreshed = self.client.post(
            "/api/auth/refresh/", {"refresh": refresh}, format="json"
        )
        self.assertEqual(refreshed.status_code, status.HTTP_200_OK)
        new_refresh = refreshed.data["refresh"]

        logout = self.client.post(
            "/api/auth/logout/", {"refresh": new_refresh}, format="json"
        )
        self.assertEqual(logout.status_code, status.HTTP_205_RESET_CONTENT)

        reused = self.client.post(
            "/api/auth/refresh/", {"refresh": new_refresh}, format="json"
        )
        self.assertIn(reused.status_code, (status.HTTP_400_BAD_REQUEST, status.HTTP_401_UNAUTHORIZED))

    def test_change_password(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(
            "/api/auth/change-password/",
            {"old_password": "secret123", "new_password": "newpass123"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(self.user.check_password("newpass123"))

    def test_change_password_wrong_old(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(
            "/api/auth/change-password/",
            {"old_password": "nope", "new_password": "newpass123"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)