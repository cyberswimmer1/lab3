from django.contrib.auth.models import User
from django.test import TestCase, Client
from django.urls import reverse

from shop.models import Product


class RegisterViewTestCase(TestCase):
    def test_webpage_accessibility(self):
        response = self.client.get(reverse("register"))

        self.assertEqual(response.status_code, 200)

    def test_correct_template(self):
        response = self.client.get(reverse("register"))

        self.assertTemplateUsed(response, "shop/register.html")

    def test_user_is_created_and_logged_in(self):
        data = {
            "username": "student",
            "email": "student@example.com",
            "password1": "Qw7&vLp92!mRz4",
            "password2": "Qw7&vLp92!mRz4"
        }

        response = self.client.post(reverse("register"), data)

        self.assertRedirects(response, reverse("index"))
        self.assertEqual(User.objects.count(), 1)
        self.assertTrue(User.objects.filter(username="student").exists())
        self.assertIn("_auth_user_id", self.client.session)

    def test_duplicate_username_is_rejected(self):
        User.objects.create_user("student", password="Password12345")

        data = {
            "username": "student",
            "password1": "Password12345",
            "password2": "Password12345"
        }

        response = self.client.post(reverse("register"), data)

        self.assertEqual(User.objects.count(), 1)
        self.assertIn("username", response.context["form"].errors)

    def test_password_mismatch_is_rejected(self):
        data = {
            "username": "student",
            "password1": "Password12345",
            "password2": "WrongPassword12345"
        }

        response = self.client.post(reverse("register"), data)

        self.assertEqual(User.objects.count(), 0)
        self.assertIn("password2", response.context["form"].errors)


class LoginViewTestCase(TestCase):
    def setUp(self):
        self.credentials = {
            "username": "student",
            "password": "Password12345"
        }
        self.user = User.objects.create_user(**self.credentials)

    def test_webpage_accessibility(self):
        response = self.client.get(reverse("login"))

        self.assertEqual(response.status_code, 200)

    def test_correct_template(self):
        response = self.client.get(reverse("login"))

        self.assertTemplateUsed(response, "shop/login.html")

    def test_login_with_valid_credentials(self):
        response = self.client.post(reverse("login"), self.credentials)

        self.assertRedirects(response, reverse("index"))
        self.assertEqual(
            int(self.client.session["_auth_user_id"]),
            self.user.pk
        )

    def test_login_with_invalid_credentials(self):
        data = {
            "username": "student",
            "password": "WrongPassword12345"
        }

        response = self.client.post(reverse("login"), data)

        self.assertEqual(response.status_code, 200)
        self.assertIn("__all__", response.context["form"].errors)


class LogoutViewTestCase(TestCase):
    def setUp(self):
        self.credentials = {
            "username": "student",
            "password": "Password12345"
        }
        self.user = User.objects.create_user(**self.credentials)

    def test_logout(self):
        self.client.login(**self.credentials)

        response = self.client.get(reverse("logout"))

        self.assertRedirects(response, reverse("index"))
        self.assertNotIn("_auth_user_id", self.client.session)


class AuthLinksTestCase(TestCase):
    def setUp(self):
        self.credentials = {
            "username": "student",
            "password": "Password12345"
        }
        self.user = User.objects.create_user(**self.credentials)

        self.product = Product.objects.create(
            name="book",
            price=740
        )

    def test_index_shows_login_and_register_links_for_anonymous(self):
        response = self.client.get(reverse("index"))

        self.assertContains(response, reverse("login"))
        self.assertContains(response, reverse("register"))

    def test_index_shows_logout_link_for_authenticated_user(self):
        self.client.login(username="student", password="Password12345")

        response = self.client.get(reverse("index"))

        self.assertContains(response, reverse("logout"))

    def test_purchase_form_prefills_person_for_authenticated_user(self):
        self.client.login(username="student", password="Password12345")

        response = self.client.get(reverse("buy", args=[self.product.id]))

        self.assertContains(response, 'value="student"')
