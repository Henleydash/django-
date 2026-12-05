from django.test import TestCase
from django.urls import reverse

from clients.models import Client
from .models import User


class AccountsTests(TestCase):
    def test_superuser_is_admin(self):
        u = User.objects.create_superuser("root", "r@r.com", "pass12345")
        self.assertEqual(u.role, User.ROLE_ADMIN)

    def test_register_creates_client_user_and_profile(self):
        r = self.client.post(reverse("accounts:register"), {
            "username": "bob", "first_name": "Bob", "last_name": "B", "email": "b@b.com",
            "phone": "70", "password1": "Sup3rpass!x", "password2": "Sup3rpass!x"})
        self.assertEqual(r.status_code, 302)
        user = User.objects.get(username="bob")
        self.assertEqual(user.role, User.ROLE_CLIENT)
        self.assertTrue(Client.objects.filter(user=user).exists())

    def test_client_cannot_access_admin_pages(self):
        User.objects.create_user("cli", password="pass12345", role=User.ROLE_CLIENT)
        self.client.login(username="cli", password="pass12345")
        for name in ("sales:sale_list", "clients:client_list", "menu:category_list"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 403)

    def test_other_superuser_cannot_manage_admins(self):
        User.objects.create_superuser("admin", "admin@example.com", "pass12345")
        self.client.login(username="admin", password="pass12345")
        self.assertEqual(self.client.get(reverse("clients:admin_list")).status_code, 403)
        self.assertEqual(self.client.get(reverse("clients:admin_add")).status_code, 403)
        self.assertNotContains(self.client.get(reverse("clients:client_list")), "Admins")
        self.assertEqual(self.client.get(reverse("clients:client_list")).status_code, 200)

    def test_admintest_can_manage_admins(self):
        User.objects.create_superuser("admintest", "admin@example.com", "pass12345")
        self.client.login(username="admintest", password="pass12345")
        self.assertEqual(self.client.get(reverse("clients:admin_list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("clients:admin_add")).status_code, 200)

    def test_anonymous_is_redirected_to_login(self):
        r = self.client.get(reverse("dashboard:home"))
        self.assertEqual(r.status_code, 302)
        self.assertIn("/accounts/login/", r.url)
