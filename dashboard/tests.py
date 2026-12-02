from django.test import TestCase
from django.urls import reverse

from accounts.models import User


class StatsAccessTests(TestCase):
    def test_admin_can_see_stats(self):
        User.objects.create_user("adm", password="pass12345", role=User.ROLE_ADMIN)
        self.client.login(username="adm", password="pass12345")
        self.assertEqual(self.client.get(reverse("dashboard:stats")).status_code, 200)

    def test_client_cannot_see_stats(self):
        User.objects.create_user("cli", password="pass12345", role=User.ROLE_CLIENT)
        self.client.login(username="cli", password="pass12345")
        self.assertEqual(self.client.get(reverse("dashboard:stats")).status_code, 403)

    def test_client_sees_menu_but_no_admin_links(self):
        User.objects.create_user("cli", password="pass12345", role=User.ROLE_CLIENT)
        self.client.login(username="cli", password="pass12345")
        r = self.client.get(reverse("dashboard:home"))
        self.assertContains(r, "Profil")
        self.assertNotContains(r, "Statistiques")
        self.assertNotContains(r, "Admins")
