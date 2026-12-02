from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from .models import Category, Dish


class MenuTests(TestCase):
    def setUp(self):
        User.objects.create_user("adm", password="pass12345", role=User.ROLE_ADMIN)
        self.client.login(username="adm", password="pass12345")
        cat = Category.objects.create(name="Plats")
        Dish.objects.create(name="Riz gras", price=1500, category=cat)
        Dish.objects.create(name="Poulet braisé", price=3000, category=cat)

    def test_home_shows_dishes_and_category_tabs(self):
        r = self.client.get(reverse("dashboard:home"))
        self.assertContains(r, "Riz gras")
        self.assertContains(r, "Poulet braisé")
        self.assertContains(r, 'data-cat="all"')

    def test_old_menu_url_redirects_to_home(self):
        r = self.client.get(reverse("menu:dish_list"))
        self.assertRedirects(r, reverse("dashboard:home"))

    def test_admin_can_add_dish(self):
        cat = Category.objects.first()
        r = self.client.post(reverse("menu:dish_add"), {"name": "Tô", "price": 1200, "category": cat.pk, "available": "on"})
        self.assertEqual(r.status_code, 302)
        self.assertTrue(Dish.objects.filter(name="Tô").exists())


class DishDeleteTests(TestCase):
    def setUp(self):
        User.objects.create_user("adm", password="pass12345", role=User.ROLE_ADMIN)
        self.client.login(username="adm", password="pass12345")
        self.cat = Category.objects.create(name="Plats")

    def _sold_dish(self):
        from clients.models import Client
        from sales.models import Sale, SaleLine
        dish = Dish.objects.create(name="Riz gras", price=1500, category=self.cat)
        sale = Sale.objects.create(client=Client.objects.create(first_name="A", last_name="B"))
        line = SaleLine.objects.create(sale=sale, dish=dish, quantity=2)
        sale.recompute_total()
        return dish, sale, line

    def test_unsold_dish_is_really_deleted(self):
        dish = Dish.objects.create(name="Tô", price=1200, category=self.cat)
        r = self.client.post(reverse("menu:dish_delete", args=[dish.pk]))
        self.assertEqual(r.status_code, 302)
        self.assertFalse(Dish.objects.filter(pk=dish.pk).exists())

    def test_sold_dish_is_removed_from_menu_but_sales_are_kept(self):
        dish, sale, line = self._sold_dish()
        r = self.client.post(reverse("menu:dish_delete", args=[dish.pk]), follow=True)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "retiré du menu")
        dish.refresh_from_db()
        self.assertTrue(dish.is_archived)
        self.assertNotContains(self.client.get(reverse("dashboard:home")), "Riz gras")      # plus au menu
        detail = self.client.get(reverse("sales:sale_detail", args=[sale.pk]))
        self.assertContains(detail, "Riz gras")                                              # toujours dans la vente
        sale.refresh_from_db()
        self.assertEqual(sale.total, 3000)                                                   # total inchangé

    def test_archived_dish_stays_selectable_on_its_existing_sale_line(self):
        from sales.forms import SaleLineForm
        dish, sale, line = self._sold_dish()
        dish.is_archived = True
        dish.available = False
        dish.save()
        form = SaleLineForm(instance=line)
        self.assertIn(dish, form.fields["dish"].queryset)
        self.assertNotIn(dish, SaleLineForm().fields["dish"].queryset)                       # mais pas pour une nouvelle ligne

    def test_category_tab_disappears_when_all_its_dishes_are_archived(self):
        dish, sale, line = self._sold_dish()
        self.client.post(reverse("menu:dish_delete", args=[dish.pk]))
        self.assertNotContains(self.client.get(reverse("dashboard:home")), 'data-cat="%d"' % self.cat.pk)
