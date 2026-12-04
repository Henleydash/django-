from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from clients.models import Client
from menu.models import Category, Dish
from sales.models import Sale, SaleLine
from .repositories import StatsRepository


def make_sale(days_ago, status="paid", qty=2, price=1000, dish=None, client=None):
    client = client or Client.objects.get_or_create(first_name="Awa", last_name="O")[0]
    dish = dish or Dish.objects.get_or_create(
        name="Riz gras", defaults={"price": price, "category": Category.objects.get_or_create(name="Plats")[0]})[0]
    sale = Sale.objects.create(client=client, status=status)
    Sale.objects.filter(pk=sale.pk).update(date=timezone.now() - timedelta(days=days_ago))
    SaleLine.objects.create(sale=sale, dish=dish, quantity=qty, unit_price=price)
    sale.recompute_total()
    return sale


class HomeByRoleTests(TestCase):
    def test_admin_lands_on_dashboard(self):
        User.objects.create_user("adm", password="pass12345", role=User.ROLE_ADMIN, first_name="Issa")
        self.client.login(username="adm", password="pass12345")
        r = self.client.get(reverse("dashboard:home"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Bonjour")
        self.assertContains(r, "Issa")
        self.assertContains(r, "Chiffre d'affaires")

    def test_dashboard_works_with_an_empty_database(self):
        User.objects.create_user("adm", password="pass12345", role=User.ROLE_ADMIN)
        self.client.login(username="adm", password="pass12345")
        for days in ("7", "30", "90", "365", "abc"):
            self.assertEqual(self.client.get(reverse("dashboard:home"), {"days": days}).status_code, 200)

    def test_client_is_sent_to_the_menu(self):
        User.objects.create_user("cli", password="pass12345", role=User.ROLE_CLIENT)
        self.client.login(username="cli", password="pass12345")
        self.assertRedirects(self.client.get(reverse("dashboard:home")), reverse("menu:dish_list"))

    def test_client_sees_menu_but_no_admin_links(self):
        User.objects.create_user("cli", password="pass12345", role=User.ROLE_CLIENT)
        self.client.login(username="cli", password="pass12345")
        r = self.client.get(reverse("menu:dish_list"))
        self.assertContains(r, "Profil")
        self.assertNotContains(r, "Tableau de bord")
        self.assertNotContains(r, "Admins")
        self.assertNotContains(r, "Ajouter un plat")


class StatsRepositoryTests(TestCase):
    def test_period_filters_sales(self):
        make_sale(days_ago=2)
        make_sale(days_ago=40)
        self.assertEqual(StatsRepository.totals(30)["sales_count"], 1)
        self.assertEqual(StatsRepository.totals(90)["sales_count"], 2)

    def test_revenue_and_average_ticket(self):
        make_sale(days_ago=1, qty=2, price=1000)
        make_sale(days_ago=1, qty=4, price=1000)
        t = StatsRepository.totals(30)
        self.assertEqual(t["revenue"], 6000)
        self.assertEqual(t["avg_ticket"], 3000)

    def test_change_compared_to_previous_period(self):
        make_sale(days_ago=3, qty=3, price=1000)    # période courante (7 j) : 3000
        make_sale(days_ago=10, qty=2, price=1000)   # période précédente : 2000
        self.assertEqual(StatsRepository.totals(7)["change"], 50.0)

    def test_cancelled_sales_are_not_counted_as_revenue(self):
        make_sale(days_ago=1, status="cancelled")
        make_sale(days_ago=1, status="pending")
        self.assertEqual(StatsRepository.totals(30)["revenue"], 0)

    def test_status_shares_add_up(self):
        make_sale(days_ago=1, status="paid")
        make_sale(days_ago=1, status="pending")
        by_key = {s["key"]: s for s in StatsRepository.sales_by_status(30)}
        self.assertEqual(by_key["paid"]["pct"], 50)
        self.assertEqual(by_key["cancelled"]["value"], 0)

    def test_sales_per_day_has_one_point_per_day(self):
        make_sale(days_ago=1)
        points = StatsRepository.sales_per_day(7)
        self.assertEqual(len(points), 7)
        self.assertEqual(sum(p["value"] for p in points), 2000)
