from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from .models import Profile


class ProfileSignalTests(TestCase):
    """Verify the post_save signal creates a Profile for every User."""

    def test_profile_created_with_user(self):
        user = User.objects.create_user(username="testuser", password="x")
        self.assertTrue(hasattr(user, "profile"))
        self.assertEqual(user.profile.slug, "testuser")
        self.assertEqual(user.profile.display_name, "testuser")

    def test_slug_collision_gets_suffixed(self):
        # Two DIFFERENT usernames that slugify to the same string.
        # "test.user" and "testuser" are distinct usernames (the dot matters
        # to MySQL), but slugify() strips the dot — both become "testuser".
        user1 = User.objects.create_user(username="test.user", password="x")
        user2 = User.objects.create_user(username="testuser", password="x")
        self.assertEqual(user1.profile.slug, "testuser")
        self.assertNotEqual(user1.profile.slug, user2.profile.slug)
        self.assertEqual(user2.profile.slug, f"testuser-{user2.id}")

class SignupTests(TestCase):
    def test_signup_get_loads(self):
        response = self.client.get(reverse("accounts:signup"))
        self.assertEqual(response.status_code, 200)

    def test_signup_post_creates_user_and_profile(self):
        response = self.client.post(reverse("accounts:signup"), {
            "username": "newuser",
            "email": "new@test.com",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newuser").exists())
        user = User.objects.get(username="newuser")
        self.assertTrue(hasattr(user, "profile"))

    def test_signup_rejects_duplicate_username(self):
        User.objects.create_user(username="dup", password="x")
        response = self.client.post(reverse("accounts:signup"), {
            "username": "dup",
            "email": "dup@test.com",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        })
        # Form re-rendered with error (not a redirect)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.filter(username="dup").count(), 1)


class LoginTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="loginuser", password="TestPass123!"
        )

    def test_login_get_loads(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)

    def test_login_success(self):
        response = self.client.post(reverse("accounts:login"), {
            "username": "loginuser",
            "password": "TestPass123!",
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn("_auth_user_id", self.client.session)

    def test_login_wrong_password_rejected(self):
        response = self.client.post(reverse("accounts:login"), {
            "username": "loginuser",
            "password": "wrongpass",
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)


class LogoutTests(TestCase):
    def setUp(self):
        User.objects.create_user(username="logoutuser", password="TestPass123!")
        self.client.login(username="logoutuser", password="TestPass123!")

    def test_logout_via_post_works(self):
        response = self.client.post(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 302)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_via_get_is_rejected(self):
        # @require_POST must block GET (Django 5 security rule)
        response = self.client.get(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 405)